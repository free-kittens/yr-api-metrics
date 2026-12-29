# Builds the ANSI .nfo banner and the badges at the top of README.md, in the
# style of the free-kittens profile and the engineering baseline. GitHub shows
# it in colour inside an ```ansi code block.
# Run: python3 scripts/banner.py         (rewrites the banner in README.md)
#      python3 scripts/banner.py --check (fails if README.md is out of date)
import itertools
import os
import sys

# A block font with box-drawing shadows ("ANSI Shadow" style), drawn here so
# the banner needs nothing installed.
GLYPHS = {
    "Y": ["██╗   ██╗", "╚██╗ ██╔╝", " ╚████╔╝ ", "  ╚██╔╝  ", "   ██║   ", "   ╚═╝   "],
    "R": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔══██╗", "██║  ██║", "╚═╝  ╚═╝"],
    "M": ["███╗   ███╗", "████╗ ████║", "██╔████╔██║", "██║╚██╔╝██║", "██║ ╚═╝ ██║", "╚═╝     ╚═╝"],
    "E": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"],
    "T": ["████████╗", "╚══██╔══╝", "   ██║   ", "   ██║   ", "   ██║   ", "   ╚═╝   "],
    "I": ["██╗", "██║", "██║", "██║", "██║", "╚═╝"],
    "C": [" ██████╗", "██╔════╝", "██║     ", "██║     ", "╚██████╗", " ╚═════╝"],
    "S": ["███████╗", "██╔════╝", "███████╗", "╚════██║", "███████║", "╚══════╝"],
    " ": ["   "] * 6,
}
WORD = "YR METRICS"
W = 96

METRICS = [
    ("air temperature", "weather_air_temperature_celsius"),
    ("humidity", "weather_relative_humidity_percent"),
    ("pressure", "weather_air_pressure_at_sea_level_hpa"),
    ("cloud cover", "weather_cloud_area_fraction_percent"),
    ("wind", "weather_wind_speed_meters_per_second"),
    ("rain", "weather_next_1_hours_precipitation_amount_mm"),
    ("exporter health", "weather_exporter_up"),
]

REPO = "free-kittens/yr-api-metrics"
BADGES = [
    f"[![test](https://img.shields.io/github/actions/workflow/status/{REPO}/test.yml?branch=main&label=test&style=flat-square&color=b048b5)](https://github.com/{REPO}/actions/workflows/test.yml)",
    f"[![image](https://img.shields.io/github/actions/workflow/status/{REPO}/image.yml?label=image&style=flat-square&color=b048b5)](https://github.com/{REPO}/actions/workflows/image.yml)",
    f"[![commits](https://img.shields.io/github/actions/workflow/status/{REPO}/commits.yml?label=commits&style=flat-square&color=b048b5)](https://github.com/{REPO}/actions/workflows/commits.yml)",
    f"[![release](https://img.shields.io/github/v/release/{REPO}?display_name=tag&sort=semver&style=flat-square&color=b048b5)](https://github.com/{REPO}/releases)",
    f"[![ghcr.io](https://img.shields.io/badge/ghcr.io-amd64%20%7C%20arm64-3b4cc0?style=flat-square)](https://github.com/{REPO}/pkgs/container/yr-api-metrics)",
    f"[![license](https://img.shields.io/github/license/{REPO}?style=flat-square&color=3b4cc0)](LICENSE)",
    "[![data](https://img.shields.io/badge/data-MET%20Norway%20CC%20BY%204.0-3b4cc0?style=flat-square)](https://creativecommons.org/licenses/by/4.0/)",
    "[![conventional commits](https://img.shields.io/badge/conventional%20commits-1.0.0-3b4cc0?style=flat-square)](https://www.conventionalcommits.org)",
]

ESC = "\x1b["


def c(code, s):
    return f"{ESC}{code}m{s}{ESC}0m"


def tag():
    """The word in the block font: blocks shade from white to purple, top to
    bottom, and the box-drawing shadow is blue."""
    shades = ["1;37", "1;37", "1;35", "1;35", "0;35", "0;35"]
    rows = ["".join(GLYPHS[ch][r] for ch in WORD) for r in range(6)]
    width = max(len(r) for r in rows)
    lines = []
    for r, text in enumerate(rows):
        def kind(ch, r=r):
            return None if ch == " " else (shades[r] if ch == "█" else "0;34")

        out = ""
        for k, grp in itertools.groupby(text, key=kind):
            txt = "".join(grp)
            out += txt if k is None else c(k, txt)
        lines.append((" " * ((W - width) // 2) + out).rstrip())
    return lines


def center(s, visible):
    return " " * ((W - visible) // 2) + s


def section(name):
    return c("0;34", "══") + c("0;35", "[ ") + c("1;35", name) + c("0;35", " ]") + c("0;34", "═" * (W - 6 - len(name)))


def field(k, v, col="1;37"):
    return c("2;37", f"{k:<8}:") + " " + c(col, v)


def row(k1, v1, k2, v2, col2="1;37"):
    return "  " + field(k1, v1) + " " * (38 - 10 - len(v1)) + field(k2, v2, col2)


def joined(words):
    return c("0;35", "  ┼  ").join(c("1;37", w) for w in words), sum(map(len, words)) + 5 * (len(words) - 1)


def banner():
    bar = "█" * 34
    top = (c("0;35", "╲  ╲  ") + c("0;34", "────════") + c("0;35", "░▒▓") + c("0;34", bar)
           + c("0;35", "▓▒░") + c("0;34", "════────") + c("0;35", "  ╱  ╱"))
    top_vis = 6 + 8 + 3 + len(bar) + 3 + 8 + 6
    sub = "w e a t h e r   e x p o r t e r"
    mid1 = c("0;34", "╲ ╲") + " " * 6 + c("0;35", "╲") + "   " + c("1;37", sub) + "   " + c("0;35", "╱") + " " * 6 + c("0;34", "╱ ╱")
    mid_vis = 3 + 6 + 1 + 3 + len(sub) + 3 + 1 + 6 + 3
    left = (len(sub) - 5) // 2
    mid2 = (c("0;34", "╱ ╱") + " " * 6 + c("0;35", "╱") + " " * (3 + left) + c("1;35", "=^.^=")
            + " " * (3 + len(sub) - 5 - left) + c("0;35", "╲") + " " * 6 + c("0;34", "╲ ╲"))
    words, words_vis = joined(["met norway", "prometheus", "grafana"])
    bot = c("0;34", "────════") + c("0;35", "▓▒░") + "   " + words + "   " + c("0;35", "░▒▓") + c("0;34", "════────")
    bot_vis = 8 + 3 + 3 + words_vis + 3 + 3 + 8

    lines = ["```ansi", "", center(top, top_vis), center(mid1, mid_vis), ""]
    lines += tag()
    lines += ["", center(mid2, mid_vis), center(bot, bot_vis), ""]
    lines.append(c("0;34", "═" * W))
    lines.append(row("SOURCE", "met norway forecast", "SERVES", "/metrics on 8000", "0;35"))
    lines.append(row("LANG", "python", "ARCH", "amd64 / arm64", "0;35"))
    lines.append(section("METRICS"))
    for name, metric in METRICS:
        lines.append("  " + c("1;37", f"{name:<20}") + c("0;37", metric))
    lines.append(section("CREDIT"))
    lines.append("")
    credit, _ = joined(["forecast by met norway", "cc by 4.0", "nlod 2.0"])
    lines.append("  " + credit)
    lines.append("")
    lines.append(c("0;34", "─" * W))
    left, right = "  yr-api-metrics.nfo", "free-kittens // purr // eof  "
    lines.append(c("2;37", left + " " * (W - len(left) - len(right)) + right))
    lines.append("```")
    lines.append("")
    lines.append(" ".join(BADGES))
    return "\n".join(lines) + "\n"


def main():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")
    readme = open(path, encoding="utf-8").read()
    # The banner is everything before the first Markdown heading.
    body = readme[readme.index("# yr-api-metrics"):]
    new = banner() + "\n" + body
    if "--check" in sys.argv:
        if new != readme:
            sys.exit("README.md banner is out of date: run python3 scripts/banner.py")
        print("banner OK")
        return
    open(path, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main()
