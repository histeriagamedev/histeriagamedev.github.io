# Histeria Gamedev website

Static site of the studio, served at https://histeriagamedev.com/.

- `build.py`: the texts in five languages and the page. `python build.py` writes the `index.html` files; do not edit those by hand.
- `scroll.js`: the backgrounds stay still behind the page; it fades and zooms each one in as its game arrives, and plays only the videos on screen.
- `tools/render_planet.py` (Blender), `tools/videos.py` (ffmpeg) and `tools/images.py` (Pillow): the header's planet, the background videos and the images, made from the games' own projects, takes and marketing folders.
- `city-races/`: the page of City Races, with its own `build.py` and README.
- `app-ads.txt`: authorized ad sellers of City Races. Ad crawlers only read it at the root of the domain. Unity's list is in Unity Dashboard › Unity Ads Monetization › Organization settings; check it monthly. While the old address redirects here, the `santiandrade.github.io` repository keeps a copy: change both.
- `CNAME`: the domain, read by GitHub Pages, which serves the `main` branch as it is. The DNS is at Cloudflare.
