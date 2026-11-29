#!/usr/bin/env python3
"""relay.py —— 通过 socket 原样转发 stdio；服务端/客户端二合一。
  python relay.py                    # 启动服务端（Ctrl+C 退出）
  python relay.py <命令> [参数...]    # 客户端：让服务端执行命令并原样回显
"""
import json, os, shutil, socket, subprocess, sys, threading, time

HOST, PORT = "127.0.0.1", 9000

# 白名单：只允许这些命令。只放有独立 exe 的；
# dir/date/cd/echo 是 cmd 内建，subprocess 直接调用会失败，别放。
ALLOWED = {"es"}

def check(argv):
    """校验 argv；返回 (可执行文件绝对路径列表, None) 或 (None, 错误信息)。"""
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
        return None, "argv must be non-empty list[str]"
    tool = argv[0]
    if tool not in ALLOWED:
        return None, f"tool not allowed: {tool!r}  (allowed: {', '.join(sorted(ALLOWED))})"
    exe = shutil.which(tool)
    if exe is None:
        return None, f"tool not found in PATH: {tool!r}"
    return [exe, *argv[1:]], None

def serve():
    s = socket.socket()
    if os.name != "nt":
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    s.settimeout(0.5)                  # 让 accept 定期返回，Ctrl+C 才有效
    print(f"listening {HOST}:{PORT}  (Ctrl+C 退出)", flush=True)
    try:
        while True:
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            try:
                with conn:
                    conn.settimeout(10)
                    run_one(conn)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print("error:", e, flush=True)   # 单个连接出错不拖垮服务端
    except KeyboardInterrupt:
        pass
    finally:
        s.close()

def run_one(conn):
    argv = json.loads(conn.makefile("rb").readline())
    cmd, err = check(argv)                       # 服务端校验：真正的安全边界
    if err:
        conn.sendall(f"error: {err}\n".encode())
        return
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except Exception as e:
        conn.sendall(f"error: {e}\n".encode())
        return

    def pump():                                  # 子进程输出 -> socket，纯字节
        try:
            for b in iter(lambda: p.stdout.read(4096), b""):
                conn.sendall(b)
        except OSError:
            pass

    threading.Thread(target=pump, daemon=True).start()
    try:
        while p.poll() is None:                  # poll 循环，Ctrl+C 能及时响应
            time.sleep(0.2)
    except KeyboardInterrupt:
        p.terminate()
        raise

def client(argv):
    s = socket.create_connection((HOST, PORT))
    s.sendall((json.dumps(argv) + "\n").encode())   # 发原始 argv，服务端再校验+解析
    try:
        while True:
            b = s.recv(4096)
            if not b:
                break
            sys.stdout.buffer.write(b)               # 字节原样写到控制台
            sys.stdout.buffer.flush()
    finally:
        s.close()

if __name__ == "__main__":
    if len(sys.argv) == 1:
        serve()
    else:
        client(sys.argv[1:])