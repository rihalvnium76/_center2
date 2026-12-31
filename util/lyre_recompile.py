import subprocess
import sys

def recompile(lyre_compiler: str, songs_and_flags: dict[str, list[list[str]]]):
    songs = songs_and_flags.items()
    song_count = len(songs)
    for song_idx, (song, args_list) in enumerate(songs):
        arg_count = len(args_list)
        for arg_idx, args in enumerate(args_list):
            final_args = [
                sys.executable,
                lyre_compiler,
                *args,
                "--",
                song,
            ]
            print(f"[Song {song_idx + 1}/{song_count}| Arg {arg_idx + 1}/{arg_count}] {song}: {" ".join(args)}")
            subprocess.run(final_args)
            print()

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
