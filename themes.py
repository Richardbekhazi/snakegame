# themes.py
# Palettes + (optional) remote sprite URLs per theme.
# We default to procedural rendering using these palettes.
# If you want to override with PNGs, put files under assets/<theme>/
#   head.png, body.png, food.png, wall.png, floor.png

THEME_NAMES = ["Classic", "Fire", "Water", "Air", "Earth"]

# Simple palettes (RGB) used to draw procedural sprites
PALETTES = {
    "Classic": {
        "floor1": (24,24,24), "floor2": (28,28,28),
        "wall1": (60,60,60),  "wall2": (90,90,90),
        "body_dark": (110,190,255), "body_light": (160,220,255),
        "head": (70,160,255), "food": (230,65,65)
    },
    "Fire": {
        "floor1": (28,18,18), "floor2": (36,20,20),
        "wall1": (80,35,20),  "wall2": (110,45,25),
        "body_dark": (220,110,40), "body_light": (255,155,70),
        "head": (255,110,40), "food": (255,60,40)
    },
    "Water": {
        "floor1": (18,22,30), "floor2": (20,26,36),
        "wall1": (35,60,90),  "wall2": (42,75,108),
        "body_dark": (60,150,230), "body_light": (120,190,250),
        "head": (70,170,255), "food": (255,225,90)
    },
    "Air": {
        "floor1": (20,22,24), "floor2": (26,28,30),
        "wall1": (90,90,100), "wall2": (120,120,130),
        "body_dark": (180,220,255), "body_light": (220,240,255),
        "head": (230,250,255), "food": (255,200,120)
    },
    "Earth": {
        "floor1": (22,20,18), "floor2": (26,24,20),
        "wall1": (60,48,32),  "wall2": (86,68,46),
        "body_dark": (100,160,90), "body_light": (150,200,130),
        "head": (130,200,110), "food": (230,120,60)
    },
}

# Optional CC0/royalty-free sprite URLs (Kenney-style placeholders).
# If these are reachable they’ll be downloaded to assets/<theme>/.
# If not, the game will render procedural sprites using the palettes above.
URLS = {
    "Fire":  {
        "head":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/fire_head.png",
        "body":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/fire_body.png",
        "food":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/food_gem_red.png",
        "wall":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/wall_brick_red.png",
        "floor": "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/floor_dark.png",
    },
    "Water": {
        "head":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/water_head.png",
        "body":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/water_body.png",
        "food":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/food_gem_yellow.png",
        "wall":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/wall_brick_blue.png",
        "floor": "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/floor_dark.png",
    },
    "Air":   {
        "head":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/air_head.png",
        "body":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/air_body.png",
        "food":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/food_gem_white.png",
        "wall":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/wall_brick_gray.png",
        "floor": "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/floor_dark.png",
    },
    "Earth": {
        "head":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/earth_head.png",
        "body":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/earth_body.png",
        "food":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/food_gem_orange.png",
        "wall":  "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/wall_brick_brown.png",
        "floor": "https://raw.githubusercontent.com/kaelhemken/public-sample-assets/main/snake/floor_dark.png",
    },
}
