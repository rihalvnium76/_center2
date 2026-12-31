import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

def recompile(lyre_compiler: str, songs_and_flags: dict[str, list[list[str]]]):
    def convert(job: tuple[str, str, list[str]]) -> str:
        title, song, args = job
        done = subprocess.run(
            [sys.executable, lyre_compiler, *args, "--", song],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        return f"{title}\n{done.stdout}"

    song_count = len(songs_and_flags)
    jobs = [
        (f"[Song {song_idx}/{song_count}| Arg {arg_idx}/{len(args_list)}] {song}: {" ".join(args)}", song, args)
        for song_idx, (song, args_list) in enumerate(songs_and_flags.items(), 1)
        for arg_idx, args in enumerate(args_list, 1)
    ]
    # One conversion per CPU core at once, printed in the original order.
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for output in pool.map(convert, jobs):
            print(output)

def main():
    midi = "--midi"

    lyre = [midi]
    horn = ["--horn", midi]
    uku_c = ["--ukulele", "chords", midi]
    uku_n = ["--ukulele", "notes", midi]

    hold = "--hold"
    octaves = "--octaves"
    melody = "--melody"
    parts = "--parts"

    if True:
      songs_and_flags = {
          r"D:\a.mid": [[*lyre, hold], [*horn, hold], uku_c],
      }
    else:
      songs_and_flags = {
          r"D:\a.mid": [[*horn, hold]],
      }
      
    recompile(r"D:\lyre.py", songs_and_flags)

    print()
    input(">>> Press Enter to exit ")

if __name__ == "__main__":
    main()
