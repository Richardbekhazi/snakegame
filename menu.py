# menu.py
import pygame, time
from typing import Optional, Tuple
from config import *
from widgets import Button, Stepper, Toggle
from maps import make_map
from themes import THEME_NAMES

class MenuScene:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont(FONT_NAME, 22)
        self.seed = int(time.time())
        self._build_ui()

    def _build_ui(self):
        x, y, line = 40, 40, 48
        self.step_res = Stepper((x,y,360,36), "Resolution", 
                                [f"{w} x {h}" for w,h in MENU_RESOLUTIONS], 1); y+=line

        self.step_map = Stepper((x,y,360,36), "Map",
                                ["Empty","Box","Cross","Rings","Rooms","Maze-ish","Random"], 6); y+=line

        # new: Random density (always visible; used only for Random)
        self.step_density = Stepper(
            (x,y,360,36), "Random Density",
            [name for name,_ in DENSITY_OPTS],
            2
        ); y+=line

        self.step_theme = Stepper((x,y,360,36), "Theme", THEME_NAMES, 0); y+=line

        self.step_speed = Stepper((x,y,360,36), "Speed", ["Slow","Normal","Fast","Ultra"], 1); y+=line
        self.step_snakes= Stepper((x,y,360,36), "Snakes", [str(n) for n in range(1,9)], 1); y+=line

        self.tog_immortal = Toggle((x,y,360,36), "Immortal", False); y+=line
        self.tog_autoplay = Toggle((x,y,360,36), "Player Auto", False); y+=line

        self.btn_reroll = Button((x,y,160,36), "Re-roll Map", self._reroll); 
        self.btn_play   = Button((x+180,y,160,36), "▶  Play", self._play)
        self.widgets = [self.step_res, self.step_map, self.step_density, self.step_theme,
                        self.step_speed, self.step_snakes, self.tog_immortal, self.tog_autoplay,
                        self.btn_reroll, self.btn_play]
        self._pending: Optional[Tuple[str,dict]] = None

    def _tile_for_preview(self) -> int:
        gw, gh = GRID_W, GRID_H
        box_w, box_h = 420, 280
        return max(8, min((box_w//gw), (box_h//gh)))

    def _reroll(self): 
        self.seed = (self.seed * 1103515245 + 12345) & 0x7fffffff

    def _play(self):
        sp = self.step_speed.value
        speed_ms = {"Slow":280, "Normal":160, "Fast":110, "Ultra":70}[sp]
        density = DENSITY_OPTS[self.step_density.i][1]
        settings = dict(
            resolution = MENU_RESOLUTIONS[self.step_res.i],
            map_kind   = self.step_map.value,
            map_seed   = self.seed,
            density    = density,
            theme      = self.step_theme.value,
            speed_ms   = speed_ms,
            num_snakes = int(self.step_snakes.value),
            immortal   = self.tog_immortal.value,
            autoplay   = self.tog_autoplay.value,
        )
        self._pending = ("play", settings)

    @property
    def next(self): return self._pending

    def handle(self, event):
        for w in self.widgets: w.handle(event)

    def update(self, dt): pass

    def draw(self):
        self.screen.fill((12,12,12))
        t = self.font.render("SNAKE — Setup", True, COL_TEXT)
        self.screen.blit(t, (40, 10))
        for w in self.widgets: w.draw(self.screen, self.font)
        self._draw_preview(460, 40, 420, 280)
        pygame.display.flip()

    def _draw_preview(self, x, y, w, h):
        pygame.draw.rect(self.screen, COL_BTN, (x,y,w,h), border_radius=8)
        pygame.draw.rect(self.screen, COL_FRAME, (x,y,w,h), 2, border_radius=8)
        s = self.font.render(f"Preview ({self.step_map.value}, seed={self.seed%10000})", True, COL_TEXT)
        self.screen.blit(s, (x+10, y+8))
        tile = self._tile_for_preview()
        ox, oy = x+10, y+36
        gw, gh = GRID_W, GRID_H
        pygame.draw.rect(self.screen, (22,22,22), (ox,oy, gw*tile, gh*tile))
        density = DENSITY_OPTS[self.step_density.i][1]
        walls = make_map(self.step_map.value, gw, gh, seed=self.seed, density=density)
        # grid
        for cx in range(gw+1):
            X = ox + cx*tile
            pygame.draw.line(self.screen, COL_GRID, (X,oy), (X,oy+gh*tile))
        for cy in range(gh+1):
            Y = oy + cy*tile
            pygame.draw.line(self.screen, COL_GRID, (ox,Y), (ox+gw*tile,Y))
        # walls
        for (wx,wy) in walls:
            pygame.draw.rect(self.screen, (90,90,90), (ox+wx*tile, oy+wy*tile, tile, tile))
