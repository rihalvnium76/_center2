#!/usr/bin/env python3
"""relay.py —— socket 转发命令执行和 stdio；服务端/客户端二合一。
  python relay.py                    # 服务端（Ctrl+C 退出）
  python relay.py <命令> [参数...]    # 客户端
"""
import json, os, shutil, socket, subprocess, sys, threading, time
from datetime import datetime

HOST, PORT = "127.0.0.1", 9000

# 额外追加到服务端 PATH 的目录（内嵌，仅服务端生效）
EXTRA_PATH = [
    r"D:\app\Everything",
]

ALLOWED = {"es"}

def log(msg, addr=None):
    t = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prefix = f"[{t}]" + (f"[{addr}]" if addr else "")
    print(f"{prefix} {msg}", flush=True)

def check(argv):
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
        return None, "argv must be non-empty list[str]"
    tool = argv[0]
    if tool not in ALLOWED:
        return None, f"tool not allowed: {tool!r}"
    exe = shutil.which(tool)
    if exe is None:
        return None, f"tool not found in PATH: {tool!r}"
    return [exe, *argv[1:]], None

def serve():
    if EXTRA_PATH:
        os.environ["PATH"] = os.pathsep.join(EXTRA_PATH) + os.pathsep + os.environ.get("PATH", "")
    s = socket.socket()
    if os.name != "nt":
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    s.settimeout(0.5)
    log(f"listening {HOST}:{PORT}")
    try:
        while True:
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            try:
                with conn:
                    run_one(conn, addr)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                log(f"error: {e}", addr=addr[0])
    except KeyboardInterrupt:
        pass
    finally:
        s.close()

def run_one(conn, addr):
    f = conn.makefile("rb")
    try:
        argv = json.loads(f.readline())
        log(" ".join(argv), addr=addr[0])
        cmd, err = check(argv)
        if err:
            conn.sendall(f"error: {err}\n".encode())
            return
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        except Exception as e:
            conn.sendall(f"error: {e}\n".encode())
            return

        def feed():
            try:
                while True:
                    b = f.read(4096)
                    if not b:
                        break
                    p.stdin.write(b)
                    p.stdin.flush()
            except Exception:
                pass
            finally:
                try: p.stdin.close()
                except Exception: pass

        def pump():
            try:
                for b in iter(lambda: p.stdout.read(4096), b""):
                    conn.sendall(b)
            except OSError:
                pass

        threading.Thread(target=feed, daemon=True).start()
        tp = threading.Thread(target=pump, daemon=True)
        tp.start()
        try:
            while p.poll() is None:
                time.sleep(0.2)
        except KeyboardInterrupt:
            p.terminate()
            raise
        tp.join(timeout=2)
    finally:
        # 关键：让 FIN 真正发出，客户端 recv 才能收到 EOF
        try: conn.shutdown(socket.SHUT_RDWR)
        except Exception: pass
        try: f.close()
        except Exception: pass

def client(argv):
    s = socket.create_connection((HOST, PORT))
    s.sendall((json.dumps(argv) + "\n").encode())
    stdin_fd = sys.stdin.fileno()
    def feed():
        try:
            while True:
                b = os.read(stdin_fd, 4096)   # 绕开 BufferedReader 的锁
                if not b:
                    break
                s.sendall(b)
        except Exception:
            pass
        finally:
            try: s.shutdown(socket.SHUT_WR)
            except Exception: pass
    threading.Thread(target=feed, daemon=True).start()
    try:
        while True:
            b = s.recv(4096)
            if not b:
                break
            sys.stdout.buffer.write(b)
            sys.stdout.buffer.flush()
    finally:
        try: s.close()
        except Exception: pass
        sys.stdout.buffer.flush()
        os._exit(0)                           # 不等 daemon 线程，直接退

if __name__ == "__main__":
    if len(sys.argv) == 1:
        serve()
    else:
        client(sys.argv[1:])
