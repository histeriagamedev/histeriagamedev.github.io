"""Exports the images of the site to assets/. Needs Pillow.

    python images.py <Unity-CityRaces> <CityGenerator> <CityRaces-Web> <Fat Hero Adventures marketing folder> <a frame of render_planet.py>
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

GAME, GENERATOR, GAME_SITE, FAT_HERO, FRAME = map(Path, sys.argv[1:])
OUT = Path(__file__).resolve().parent.parent / "assets"


def save(image, name, width=None, quality=86):
    if width and image.width != width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    image.save(OUT / name, quality=quality, method=6)
    print(name, image.size, (OUT / name).stat().st_size // 1024, "KB")


# City Generator: the banner of its README, split into its lettering and the city next to it.
banner = Image.open(GENERATOR / "Packages/com.santiandrade.citygenerator/Editor/ToolThumbnail.png").convert("RGB")
save(banner.crop((1016, 0, 2172, 724)), "city-generator.webp", 1920, 82)
letters = banner.crop((40, 180, 1050, 530))
red, green, blue = letters.split()
alpha = ImageChops.darker(ImageChops.darker(red, green), blue).point(lambda v: max(0, min(255, int((v - 150) / 75 * 255))))
clean = ImageDraw.Draw(alpha)
for box in ((0, 0, 1010, 30), (440, 0, 1010, 195), (825, 0, 1010, 218), (979, 0, 1010, 350), (0, 326, 1010, 350)):  # bits of the city as white as the letters
    clean.rectangle(box, fill=0)
logo = Image.new("RGBA", letters.size, "white")
logo.putalpha(alpha)
save(logo.crop(logo.getchannel("A").getbbox()), "city-generator-logo.webp", 900)

# Fat Hero Adventures: its logo with the inside of the letters filled, so that it reads over the video.
logo = Image.open(FAT_HERO / "Logos/Logo1024x1024.png").convert("RGB").crop((80, 70, 950, 245))
inside = Image.new("RGB", (logo.width + 2, logo.height + 2), logo.getpixel((0, 0)))
inside.paste(logo, (1, 1))
ImageDraw.floodfill(inside, (0, 0), (255, 0, 255), thresh=60)
outside = inside.crop((1, 1, logo.width + 1, logo.height + 1))
mask = Image.new("L", logo.size, 255)
mask.putdata([0 if p == (255, 0, 255) else 255 for p in outside.get_flattened_data()])
logo.putalpha(mask)
save(logo.crop(mask.getbbox()), "fathero-logo.webp", quality=92)

save(Image.open(GAME_SITE / "assets/logo.webp").convert("RGBA"), "cityraces-logo.webp", 800, 90)

# Picture for shared links: the planet under the studio's logo.
share = Image.open(FRAME).convert("RGB").resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
studio = Image.open(OUT / "logo.png").convert("RGBA")
studio = studio.resize((620, round(studio.height * 620 / studio.width)), Image.NEAREST)
share.paste(studio, (290, 14), studio)
share.save(OUT / "share.jpg", quality=88)
