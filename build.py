"""Builds the static pages: python build.py"""
import hashlib
import html
from pathlib import Path

ROOT = Path(__file__).parent
BASE_URL = "https://histeriagamedev.com/"
CITY_RACES_URL = "https://santiandrade.github.io/city-races/"
PLAY = "https://play.google.com/store/apps/"
CITY_RACES_PLAY = PLAY + "details?id=com.histeriagamedev.cityraces"
FAT_HERO_PLAY = PLAY + "details?id=com.HisteriaGameDev.FatHeroAdventuresNew"
STUDIO_PLAY = PLAY + "dev?id=5499774387165369535"
FAT_HERO_TRAILER = "https://youtu.be/9-Q7YAG13_A"
GENERATOR_URL = "https://github.com/santiandrade/Unity-CityGenerator"
YOUTUBE_URL = "https://www.youtube.com/@histeriagamedev3064"
DISCORD_URL = "https://discord.gg/4UFcGnGVuq"

TEXTS = {
    "en": dict(
        name="English",
        languages="Languages",
        title="Histeria Gamedev: video games by Santi Andrade",
        description="The games of Histeria Gamedev: City Races, Fat Hero Adventures and the Unity tool City Generator.",
        tagline="Discover a world of games",
        city_races="Arcade driving mini-games in toy-like cities.",
        generator="The Unity tool that builds the cities of City Races. It is open source.",
        fat_hero="A platformer where you turn into your own enemies.",
        trailer="Trailer",
        soon="Coming soon",
        games="See the games",
        pause="Pause the videos",
        play="Play the videos",
        marks="Google Play is a trademark of Google LLC.",
    ),
    "es": dict(
        name="Español",
        languages="Idiomas",
        title="Histeria Gamedev: videojuegos de Santi Andrade",
        description="Los juegos de Histeria Gamedev: City Races, Fat Hero Adventures y la herramienta de Unity City Generator.",
        tagline="Descubre un mundo de juegos",
        city_races="Minijuegos arcade de conducción en ciudades de juguete.",
        generator="La herramienta de Unity que construye las ciudades de City Races. Es de código abierto.",
        fat_hero="Un juego de plataformas en el que te transformas en tus propios enemigos.",
        trailer="Tráiler",
        soon="Próximamente",
        games="Ver los juegos",
        pause="Pausar los vídeos",
        play="Reproducir los vídeos",
        marks="Google Play es una marca de Google LLC.",
    ),
    "fr": dict(
        name="Français",
        languages="Langues",
        title="Histeria Gamedev : les jeux vidéo de Santi Andrade",
        description="Les jeux d'Histeria Gamedev : City Races, Fat Hero Adventures et l'outil Unity City Generator.",
        tagline="Découvrez un monde de jeux",
        city_races="Des mini-jeux de conduite arcade dans des villes miniatures.",
        generator="L'outil Unity qui construit les villes de City Races. Il est open source.",
        fat_hero="Un jeu de plateformes où vous vous transformez en vos propres ennemis.",
        trailer="Bande-annonce",
        soon="Bientôt",
        games="Voir les jeux",
        pause="Mettre les vidéos en pause",
        play="Lire les vidéos",
        marks="Google Play est une marque de Google LLC.",
    ),
    "de": dict(
        name="Deutsch",
        languages="Sprachen",
        title="Histeria Gamedev: Videospiele von Santi Andrade",
        description="Die Spiele von Histeria Gamedev: City Races, Fat Hero Adventures und das Unity-Werkzeug City Generator.",
        tagline="Entdecke eine Welt voller Spiele",
        city_races="Arcade-Fahrspiele in Spielzeugstädten.",
        generator="Das Unity-Werkzeug, das die Städte von City Races baut. Es ist Open Source.",
        fat_hero="Ein Jump ’n’ Run, in dem du dich in deine eigenen Gegner verwandelst.",
        trailer="Trailer",
        soon="Demnächst",
        games="Zu den Spielen",
        pause="Videos anhalten",
        play="Videos abspielen",
        marks="Google Play ist eine Marke von Google LLC.",
    ),
    "it": dict(
        name="Italiano",
        languages="Lingue",
        title="Histeria Gamedev: i videogiochi di Santi Andrade",
        description="I giochi di Histeria Gamedev: City Races, Fat Hero Adventures e lo strumento per Unity City Generator.",
        tagline="Scopri un mondo di giochi",
        city_races="Minigiochi arcade di guida in città giocattolo.",
        generator="Lo strumento per Unity che costruisce le città di City Races. È open source.",
        fat_hero="Un platform in cui ti trasformi nei tuoi stessi nemici.",
        trailer="Trailer",
        soon="Prossimamente",
        games="Vedi i giochi",
        pause="Metti in pausa i video",
        play="Riproduci i video",
        marks="Google Play è un marchio di Google LLC.",
    ),
}

# Icons from Simple Icons (https://simpleicons.org, CC0), on a 24 x 24 grid.
ICONS = {
    "Google Play": "M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594zM1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924zm12.207 10.065l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973zm0 2.067l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z",
    "GitHub": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
    "App Store": "M8.8086 14.9194l6.1107-11.0368c.0837-.1513.1682-.302.2437-.4584.0685-.142.1267-.2854.1646-.4403.0803-.3259.0588-.6656-.066-.9767-.1238-.3095-.3417-.5678-.6201-.7355a1.4175 1.4175 0 0 0-.921-.1924c-.3207.043-.6135.1935-.8443.4288-.1094.1118-.1996.2361-.2832.369-.092.1463-.175.2979-.259.4492l-.3864.6979-.3865-.6979c-.0837-.1515-.1667-.303-.2587-.4492-.0837-.1329-.1739-.2572-.2835-.369-.2305-.2353-.5233-.3857-.844-.429a1.4181 1.4181 0 0 0-.921.1926c-.2784.1677-.4964.426-.6203.7355-.1246.311-.1461.6508-.066.9767.038.155.0962.2984.1648.4403.0753.1564.1598.307.2437.4584l1.248 2.2543-4.8625 8.7825H2.0295c-.1676 0-.3351-.0007-.5026.0092-.1522.009-.3004.0284-.448.0714-.3108.0906-.5822.2798-.7783.548-.195.2665-.3006.5929-.3006.9279 0 .3352.1057.6612.3006.9277.196.2683.4675.4575.7782.548.1477.043.296.0623.4481.0715.1675.01.335.009.5026.009h13.0974c.0171-.0357.059-.1294.1-.2697.415-1.4151-.6156-2.843-2.0347-2.843zM3.113 18.5418l-.7922 1.5008c-.0818.1553-.1644.31-.2384.4705-.067.1458-.124.293-.1611.452-.0785.3346-.0576.6834.0645 1.0029.1212.3175.3346.583.607.7549.2727.172.5891.2416.9013.1975.3139-.044.6005-.1986.8263-.4402.1072-.1148.1954-.2424.2772-.3787.0902-.1503.1714-.3059.2535-.4612L6 19.4636c-.0896-.149-.9473-1.4704-2.887-.9218m20.5861-3.0056a1.4707 1.4707 0 0 0-.779-.5407c-.1476-.0425-.2961-.0616-.4483-.0705-.1678-.0099-.3352-.0091-.503-.0091H18.648l-4.3891-7.817c-.6655.7005-.9632 1.485-1.0773 2.1976-.1655 1.0333.0367 2.0934.546 3.0004l5.2741 9.3933c.084.1494.167.299.2591.4435.0837.131.1739.2537.2836.364.231.2323.5238.3809.8449.4232.3192.0424.643-.0244.9217-.1899.2784-.1653.4968-.4204.621-.7257.1246-.3072.146-.6425.0658-.9641-.0381-.1529-.0962-.2945-.165-.4346-.0753-.1543-.1598-.303-.2438-.4524l-1.216-2.1662h1.596c.1677 0 .3351.0009.5029-.009.1522-.009.3007-.028.4483-.0705a1.4707 1.4707 0 0 0 .779-.5407A1.5386 1.5386 0 0 0 24 16.452a1.539 1.539 0 0 0-.3009-.9158Z",
    "Discord": "M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z",
    "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
    "Steam": "M11.979 0C5.678 0 .511 4.86.022 11.037l6.432 2.658c.545-.371 1.203-.59 1.912-.59.063 0 .125.004.188.006l2.861-4.142V8.91c0-2.495 2.028-4.524 4.524-4.524 2.494 0 4.524 2.031 4.524 4.527s-2.03 4.525-4.524 4.525h-.105l-4.076 2.911c0 .052.004.105.004.159 0 1.875-1.515 3.396-3.39 3.396-1.635 0-3.016-1.173-3.331-2.727L.436 15.27C1.862 20.307 6.486 24 11.979 24c6.627 0 11.999-5.373 11.999-12S18.605 0 11.979 0zM7.54 18.21l-1.473-.61c.262.543.714.999 1.314 1.25 1.297.539 2.793-.076 3.332-1.375.263-.63.264-1.319.005-1.949s-.75-1.121-1.377-1.383c-.624-.26-1.29-.249-1.878-.03l1.523.63c.956.4 1.409 1.5 1.009 2.455-.397.957-1.497 1.41-2.454 1.012H7.54zm11.415-9.303c0-1.662-1.353-3.015-3.015-3.015-1.665 0-3.015 1.353-3.015 3.015 0 1.665 1.35 3.015 3.015 3.015 1.663 0 3.015-1.35 3.015-3.015zm-5.273-.005c0-1.252 1.013-2.266 2.265-2.266 1.249 0 2.266 1.014 2.266 2.266 0 1.251-1.017 2.265-2.266 2.265-1.253 0-2.265-1.014-2.265-2.265z",
}


ARROW = '<svg viewBox="0 0 9 7" aria-hidden="true" shape-rendering="crispEdges"><path d="M0 0h2v1h1v1h1v1h1v-1h1v-1h1v-1h2v2h-1v1h-1v1h-1v1h-1v1h-1v-1h-1v-1h-1v-1h-1v-1h-1z"/></svg>'
ARROW_UP = '<svg viewBox="0 0 9 7" aria-hidden="true" shape-rendering="crispEdges"><path d="M0 7h2v-1h1v-1h1v-1h1v1h1v1h1v1h2v-2h-1v-1h-1v-1h-1v-1h-1v-1h-1v1h-1v1h-1v1h-1v1h-1z"/></svg>'
NEW_TAB = 'target="_blank" rel="noopener"'
SAME_TAB = 'target="_self"'  # Only for our own pages, whose studio logo leads back here.


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def button(url, label, icon_name=None, target=NEW_TAB):
    return f'<a class="button" href="{url}" {target}>{icon(icon_name) if icon_name else ""}{label}</a>'


def social(url, name):
    return f'<a href="{url}" {NEW_TAB} aria-label="{name}" title="{name}">{icon(name)}</a>'


def down(target, label):
    """The arrow that takes to the next scene."""
    return f'<a class="arrow" href="#{target}" aria-label="{label}">{ARROW}</a>'


def up(target, label):
    """The arrow that takes to the previous scene."""
    return f'<a class="arrow up" href="#{target}" aria-label="{label}">{ARROW_UP}</a>'


def versioned(name):
    """A style or script with a mark of its content, so that browsers never mix a new page with an old cached copy."""
    content = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    return f"{name}?v={hashlib.sha256(content).hexdigest()[:8]}"


def page_url(lang):
    return BASE_URL + ("" if lang == "en" else f"{lang}/")


def video(root, name, small, eager=False):
    """A looping background. Phones get the smaller file, if there is one."""
    file = f"{root}assets/video-{name}"
    sources = f'<source src="{file}-small.mp4" type="video/mp4" media="(max-width: 50rem)">' if small else ""
    return (f'<video muted loop playsinline preload="{"auto" if eager else "none"}" poster="{file}.webp">'
            f'{sources}<source src="{file}.mp4" type="video/mp4"></video>')


def build(lang):
    t = {key: html.escape(value) for key, value in TEXTS[lang].items()}
    root = "" if lang == "en" else "../"
    current = ' aria-current="page"'
    languages = "".join(
        f'<a href="{root or "./"}{"" if code == "en" else code + "/"}" lang="{code}" hreflang="{code}" '
        f'aria-label="{other["name"]}"{current if code == lang else ""}>{code.upper()}</a>'
        for code, other in TEXTS.items())
    alternates = "\n".join(f'<link rel="alternate" hreflang="{code}" href="{page_url(code)}">' for code in TEXTS)
    city_races_site = CITY_RACES_URL + ("" if lang == "en" else f"{lang}/")
    soon = "".join(f"<li>{icon(name)}{name}</li>" for name in ("App Store", "Steam"))

    page = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["title"]}</title>
<meta name="description" content="{t["description"]}">
<meta name="theme-color" content="#1a86f0">
<link rel="canonical" href="{page_url(lang)}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{BASE_URL}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t["title"]}">
<meta property="og:description" content="{t["description"]}">
<meta property="og:url" content="{page_url(lang)}">
<meta property="og:image" content="{BASE_URL}assets/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/icon.png">
<link rel="stylesheet" href="{root}{versioned("style.css")}">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
<div class="stage" aria-hidden="true">
<div class="scene" data-for="top">{video(root, "planet", True, eager=True)}</div>
<div class="scene" data-for="city-races">{video(root, "cityraces", True)}</div>
<div class="scene" data-for="city-generator"><img src="{root}assets/city-generator.webp" width="1920" height="1202" alt=""></div>
<div class="scene" data-for="fat-hero">{video(root, "fathero", False)}</div>
</div>
<header class="bar">
<a class="home" href="#top" aria-label="Histeria Gamedev"><img src="{root}assets/logo.png" width="1200" height="440" alt=""></a>
<nav aria-label="{t["languages"]}">{languages}</nav>
</header>
<main>
<section class="hero" id="top">
<h1><img src="{root}assets/logo.png" width="1200" height="440" alt="Histeria Gamedev"></h1>
<p class="tagline">{t["tagline"]}</p>
{down("city-races", t["games"])}
</section>
<section class="game" id="city-races">
<div class="content">
<h2><img src="{root}assets/cityraces-logo.webp" width="800" height="322" alt="City Races"></h2>
<p class="year">2027</p>
<p class="pitch">{t["city_races"]}</p>
<p class="links">{button(f"{CITY_RACES_PLAY}&amp;hl={lang}", "Google Play", "Google Play")}{button(city_races_site, "+INFO", target=SAME_TAB)}</p>
<div class="soon"><p>{t["soon"]}</p><ul>{soon}</ul></div>
</div>
{up("top", "Histeria Gamedev")}
{down("city-generator", "City Generator")}
</section>
<section class="game" id="city-generator">
<div class="content">
<h2><img class="glow" src="{root}assets/city-generator-logo.webp" width="900" height="307" alt="City Generator"></h2>
<p class="year">2026</p>
<p class="pitch">{t["generator"]}</p>
<p class="links">{button(GENERATOR_URL, "GitHub", "GitHub")}</p>
</div>
{up("city-races", "City Races")}
{down("fat-hero", "Fat Hero Adventures")}
</section>
<section class="game" id="fat-hero">
<div class="content">
<h2><img src="{root}assets/fathero-logo.webp" width="820" height="135" alt="Fat Hero Adventures"></h2>
<p class="year">2016</p>
<p class="pitch">{t["fat_hero"]}</p>
<p class="links">{button(f"{FAT_HERO_PLAY}&amp;hl={lang}", "Google Play", "Google Play")}{button(FAT_HERO_TRAILER, t["trailer"])}</p>
</div>
{up("city-generator", "City Generator")}
</section>
</main>
<footer>
<nav aria-label="Histeria Gamedev">
{social(DISCORD_URL, "Discord")}
{social(YOUTUBE_URL, "YouTube")}
{social(f"{STUDIO_PLAY}&amp;hl={lang}", "Google Play")}
</nav>
<small>© 2026 Histeria Gamedev. {t["marks"]}</small>
</footer>
<button class="motion" type="button" data-pause="{t["pause"]}" data-play="{t["play"]}" aria-label="{t["pause"]}" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path class="when-playing" d="M6 4h4v16H6zM14 4h4v16h-4z"/><path class="when-paused" d="M7 4l13 8-13 8z"/></svg></button>
<script src="{root}{versioned("scroll.js")}" defer></script>
</body>
</html>
"""
    target = ROOT / ("" if lang == "en" else lang) / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8", newline="\n")


for language in TEXTS:
    build(language)
