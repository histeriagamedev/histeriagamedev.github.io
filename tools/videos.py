"""Cuts and encodes the background videos. Needs ffmpeg.

    python videos.py <trailer-v3/raw folder> <Fat Hero Adventures trailer> <render_planet.py's folder> [name...]
"""
import subprocess
import sys
from pathlib import Path

RAW, FAT_HERO, PLANET = map(Path, sys.argv[1:4])
OUT = Path(__file__).resolve().parent.parent / "assets"

# City Races: takes of the trailer without interface (file, start, length).
CITY_RACES = [("X2_g_01", 1.75, 3.1), ("C13_e_01", 0, 2.1), ("C4_c_01", 0.2, 2.3), ("P1_c_01", 0.4, 2.2), ("C5_b_01", 0.2, 2.3),
              ("C12_c_01", 0, 1.95), ("P4_c_01", 0.3, 2.2), ("C2_g_01", 0.2, 2.2)]
# Fat Hero Adventures: the seconds of play of its trailer, at half speed, and the part of the picture that
# leaves the touch controls out (start, end, x, y, width). They are mirrored: the text is on the left and the hero on the right.
FAT_HERO_CUTS = [(54.5, 55.1, 200, 0, 936), (55.2, 55.6, 400, 90, 800), (49.75, 50.6, 220, 0, 936), (53.2, 54.4, 300, 194, 936)]


def encode(inputs, graph, name, sizes):
    for suffix, width, crf in sizes:
        target = OUT / f"{name}{suffix}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f"{graph},scale={width}:-2:flags=lanczos,format=yuv420p[v]",
                        "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-movflags", "+faststart",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(target)], check=True)
        print(target.name, target.stat().st_size // 1024, "KB")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / f"{name}.mp4"), "-frames:v", "1", "-c:v", "libwebp", "-quality", "80",
                    str(OUT / f"{name}.webp")], check=True)


def city_races():
    inputs = [part for file, start, length in CITY_RACES for part in ("-ss", str(start), "-t", str(length), "-i", str(RAW / f"{file}.mp4"))]
    cuts = "".join(f"[{i}:v]fps=30,scale=1920:-2,setsar=1[c{i}];" for i in range(len(CITY_RACES)))
    joined = "".join(f"[c{i}]" for i in range(len(CITY_RACES)))
    encode(inputs, f"{cuts}{joined}concat=n={len(CITY_RACES)}:v=1", "video-cityraces", (("", 1920, 28), ("-small", 1280, 29)))


def fat_hero():
    n = len(FAT_HERO_CUTS)
    cuts = f"[0:v]split={n}" + "".join(f"[s{i}]" for i in range(n)) + ";"
    cuts += "".join(f"[s{i}]trim={a}:{b},setpts=2*(PTS-STARTPTS),fps=30,crop={w}:{w * 9 // 16 // 2 * 2}:{x}:{y},scale=1280:720:flags=lanczos,hflip,setsar=1[c{i}];" for i, (a, b, x, y, w) in enumerate(FAT_HERO_CUTS))
    joined = "".join(f"[c{i}]" for i in range(n))
    encode(["-i", str(FAT_HERO)], f"{cuts}{joined}concat=n={n}:v=1", "video-fathero", (("", 1280, 23),))


def planet():
    encode(["-framerate", "30", "-i", str(PLANET / "planet_%04d.png")], "[0:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709",
           "video-planet", (("", 1920, 25), ("-small", 1280, 26)))


for job in sys.argv[4:] or ("city_races", "fat_hero", "planet"):
    globals()[job]()
