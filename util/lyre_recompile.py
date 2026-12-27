import subprocess
import sys
from typing import Literal

def recompile(lyre_compiler: str, songs_and_flags: dict[str, list[list[str]]]):
    for song, args_list in songs_and_flags.items():
        for args in args_list:
            final_args = [
                sys.executable,
                lyre_compiler,
                *args,
                "--",
                song,
            ]
            # print(final_args)
            subprocess.run(final_args)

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

    recompile(r"D:\lyre.py", {
        r"D:\a.txt": [[*lyre, hold], [*horn, hold]],
    })

    print()
    input(">>> Press Enter to exit ")

if __name__ == "__main__":
    main()
