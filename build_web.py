"""Pravi verziju igre za preglednik u mapi build/web. Treba: pip install pygbag==0.9.3

pygbag pakira cijelu mapu u kojoj je main.py, zato ovdje prvo kopiramo samo ono što igra koristi.
"""
import shutil
import subprocess
import sys
from pathlib import Path

GAME_FILES = ["main.py", "game.py", "entities.py", "settings.py", "network.py",
              "sprites.py", "cave.py", "screens.py", "ai_network.npz"]

FOLDER = Path(__file__).parent
APP = FOLDER / "build" / "flappy-dactyl"  # ime mape postaje ime paketa
OUTPUT = FOLDER / "build" / "web"

# pygbagova stranica zna rastegnuti sliku, pa omjer 800x680 ovdje zadajemo sami
STYLE = """<style>
body { background: #1e1628 !important; }
canvas.emscripten {
    width: min(100vw, 100vh * 800 / 680) !important;
    height: min(100vh, 100vw * 680 / 800) !important;
    margin: auto !important;
    outline: none;
    touch-action: none;
}
#infobox { background: #1c808a !important; color: white !important; font-family: monospace; }
</style>
</head>"""


def main():
    shutil.rmtree(APP, ignore_errors=True)
    shutil.rmtree(OUTPUT, ignore_errors=True)
    APP.mkdir(parents=True)
    for name in GAME_FILES:
        shutil.copy(FOLDER / name, APP)

    # ume_block 0: igra nema zvuka, pa ne mora čekati prvi klik; can_close 1: bez pitanja pri zatvaranju
    subprocess.run([sys.executable, "-m", "pygbag", "--build", "--title", "Flappy Dactyl",
                    "--width", "800", "--height", "680", "--ume_block", "0", "--can_close", "1",
                    str(APP)], check=True)

    shutil.copytree(APP / "build" / "web", OUTPUT)
    page = OUTPUT / "index.html"
    html = page.read_text(encoding="utf-8")
    if html.count("</head>") != 1:
        raise SystemExit("pygbag page has changed, the style could not be added")
    page.write_text(html.replace("</head>", STYLE), encoding="utf-8")
    print(f"\nReady: {OUTPUT}")


if __name__ == "__main__":
    main()
