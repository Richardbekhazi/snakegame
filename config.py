# config.py
BORDER = 16
HUD_H = 96
FONT_NAME = "consolas,menlo,dejavu sans mono,monospace"

GRID_W = 24
GRID_H = 20

COL_BG    = (18, 18, 18)
COL_GRID  = (40, 40, 40)
COL_TEXT  = (235, 235, 235)
COL_BTN   = (55, 55, 55)
COL_BTN_HI= (92, 92, 92)
COL_FRAME = (200, 200, 200)
COL_FOOD  = (230, 65, 65)

PALETTES = [
    (70,160,255), (255,200,40), (120,220,120),
    (255,120,150), (180,120,255), (255,170,90),
    (120,230,230), (200,200,200)
]

START_SPEED_MS = 160
MIN_SPEED_MS   = 40
MAX_SPEED_MS   = 480
SPEED_DELTA    = 20

MENU_RESOLUTIONS = [(900,700), (1100,800), (1280,900), (1480,960)]

# density options for Random map (used in menu + generator)
DENSITY_OPTS = [
    ("Very Sparse", 0.08),
    ("Sparse",      0.12),
    ("Normal",      0.16),
    ("Dense",       0.22),
    ("Very Dense",  0.28),
    ("Chaotic",     0.34),
]
