"""
generate_assets.py
Genera sprites placeholder (PNG) para el juego usando solo Pillow.
Ejecutar UNA VEZ antes de iniciar el juego si no tienes assets reales.

Uso:
    python generate_assets.py
"""

import os
from PIL import Image, ImageDraw

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")


def ensure_dirs():
    for d in ["player", "enemies", "tiles", "ui", "effects"]:
        os.makedirs(os.path.join(ASSET_DIR, d), exist_ok=True)


def save(img, *path_parts):
    img.save(os.path.join(ASSET_DIR, *path_parts))


# ---------------------------------------------------------------------------
# Player sprite (32x32 px)
# ---------------------------------------------------------------------------
def make_player():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Body
    d.rectangle([6, 12, 26, 28], fill=(70, 130, 180, 255))   # blue armor
    # Head
    d.rectangle([10, 4, 22, 14], fill=(220, 180, 140, 255))   # skin
    # Eyes
    d.rectangle([12, 7, 14, 9], fill=(30, 30, 30, 255))
    d.rectangle([18, 7, 20, 9], fill=(30, 30, 30, 255))
    # Sword
    d.rectangle([26, 8, 28, 22], fill=(200, 200, 200, 255))
    d.rectangle([24, 8, 29, 11], fill=(200, 200, 200, 255))
    # Legs
    d.rectangle([8, 28, 15, 32], fill=(50, 80, 120, 255))
    d.rectangle([17, 28, 24, 32], fill=(50, 80, 120, 255))
    save(img, "player", "player.png")
    print("  assets/player/player.png")


# ---------------------------------------------------------------------------
# Enemy sprites (32x32 px)
# ---------------------------------------------------------------------------
def make_enemy_goblin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([8, 2, 24, 16], fill=(80, 160, 60, 255))   # green head
    d.rectangle([10, 14, 22, 26], fill=(60, 130, 40, 255))  # body
    d.rectangle([12, 6, 14, 9], fill=(255, 60, 60, 255))    # red eyes
    d.rectangle([18, 6, 20, 9], fill=(255, 60, 60, 255))
    d.rectangle([9, 26, 14, 32], fill=(40, 100, 20, 255))   # legs
    d.rectangle([18, 26, 23, 32], fill=(40, 100, 20, 255))
    save(img, "enemies", "goblin.png")
    print("  assets/enemies/goblin.png")


def make_enemy_orc():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 2, 28, 18], fill=(160, 80, 40, 255))     # brown head (bigger)
    d.rectangle([6, 16, 26, 30], fill=(130, 60, 30, 255))   # body
    d.rectangle([10, 6, 13, 10], fill=(255, 200, 0, 255))   # yellow eyes
    d.rectangle([19, 6, 22, 10], fill=(255, 200, 0, 255))
    # Tusks
    d.rectangle([10, 16, 12, 20], fill=(240, 230, 200, 255))
    d.rectangle([20, 16, 22, 20], fill=(240, 230, 200, 255))
    d.rectangle([7, 30, 14, 32], fill=(110, 50, 20, 255))
    d.rectangle([18, 30, 25, 32], fill=(110, 50, 20, 255))
    save(img, "enemies", "orc.png")
    print("  assets/enemies/orc.png")


def make_enemy_skeleton():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([9, 1, 23, 15], fill=(230, 230, 210, 255))    # skull
    d.rectangle([12, 4, 14, 8], fill=(30, 30, 30, 255))     # eyes sockets
    d.rectangle([18, 4, 20, 8], fill=(30, 30, 30, 255))
    # Ribcage
    for y in range(16, 28, 3):
        d.rectangle([8, y, 24, y + 1], fill=(200, 200, 185, 255))
    d.rectangle([14, 14, 18, 28], fill=(200, 200, 185, 255))  # spine
    d.rectangle([8, 28, 13, 32], fill=(200, 200, 185, 255))
    d.rectangle([19, 28, 24, 32], fill=(200, 200, 185, 255))
    save(img, "enemies", "skeleton.png")
    print("  assets/enemies/skeleton.png")


def make_enemy_boss():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 2, 44, 28], fill=(120, 0, 160, 255))      # purple head
    d.rectangle([8, 24, 40, 44], fill=(90, 0, 120, 255))     # body
    d.rectangle([14, 8, 17, 14], fill=(255, 50, 50, 255))    # eyes
    d.rectangle([31, 8, 34, 14], fill=(255, 50, 50, 255))
    # Horns
    d.polygon([(10, 4), (5, -2), (15, 2)], fill=(60, 0, 80, 255))
    d.polygon([(38, 4), (43, -2), (33, 2)], fill=(60, 0, 80, 255))
    d.rectangle([10, 44, 20, 48], fill=(70, 0, 90, 255))
    d.rectangle([28, 44, 38, 48], fill=(70, 0, 90, 255))
    save(img, "enemies", "boss.png")
    print("  assets/enemies/boss.png")


# ---------------------------------------------------------------------------
# Tile sprites (16x16 px) — floor and wall
# ---------------------------------------------------------------------------
def make_tiles():
    # Floor tile
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 15], fill=(50, 45, 40, 255))    # dark stone
    d.line([0, 8, 15, 8], fill=(40, 36, 32, 255), width=1)  # seam
    d.line([8, 0, 8, 15], fill=(40, 36, 32, 255), width=1)
    save(img, "tiles", "floor.png")
    print("  assets/tiles/floor.png")

    # Wall tile
    img2 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    d2.rectangle([0, 0, 15, 15], fill=(80, 70, 60, 255))
    d2.rectangle([1, 1, 7, 7], fill=(70, 62, 52, 255))
    d2.rectangle([9, 1, 14, 7], fill=(70, 62, 52, 255))
    d2.rectangle([1, 9, 7, 14], fill=(70, 62, 52, 255))
    d2.rectangle([9, 9, 14, 14], fill=(70, 62, 52, 255))
    save(img2, "tiles", "wall.png")
    print("  assets/tiles/wall.png")

    # Background (1024x768 dark dungeon)
    bg = Image.new("RGBA", (1024, 768), (28, 24, 20, 255))
    bg_d = ImageDraw.Draw(bg)
    # Grid of floor tiles
    for tx in range(0, 1024, 16):
        for ty in range(0, 768, 16):
            bg_d.line([tx, 0, tx, 768], fill=(22, 20, 18, 255), width=1)
            bg_d.line([0, ty, 1024, ty], fill=(22, 20, 18, 255), width=1)
    save(bg, "tiles", "background.png")
    print("  assets/tiles/background.png")


# ---------------------------------------------------------------------------
# UI elements
# ---------------------------------------------------------------------------
def make_ui():
    # Health bar background (200x20)
    img = Image.new("RGBA", (200, 20), (100, 0, 0, 255))
    save(img, "ui", "health_bg.png")
    print("  assets/ui/health_bg.png")

    # Health bar fill (200x20)
    img2 = Image.new("RGBA", (200, 20), (0, 200, 0, 255))
    save(img2, "ui", "health_fill.png")
    print("  assets/ui/health_fill.png")


# ---------------------------------------------------------------------------
# Effects
# ---------------------------------------------------------------------------
def make_effects():
    # Attack slash (32x32 semi-transparent white)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([0, 32, 32, 0], fill=(255, 255, 255, 180), width=4)
    d.line([4, 32, 32, 4], fill=(255, 255, 200, 100), width=2)
    save(img, "effects", "slash.png")
    print("  assets/effects/slash.png")

    # Hit spark
    img2 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    d2.ellipse([3, 3, 13, 13], fill=(255, 220, 50, 200))
    d2.ellipse([5, 5, 11, 11], fill=(255, 255, 200, 255))
    save(img2, "effects", "hit.png")
    print("  assets/effects/hit.png")


if __name__ == "__main__":
    print("Generating placeholder assets...")
    ensure_dirs()
    make_player()
    make_enemy_goblin()
    make_enemy_orc()
    make_enemy_skeleton()
    make_enemy_boss()
    make_tiles()
    make_ui()
    make_effects()
    print("\nDone. All assets saved to assets/")
    print("Run 'python src/main.py' to start the game.")
