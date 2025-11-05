# menu_gui.py
import time, pygame, pygame_gui
from typing import Optional, Tuple
from config import GRID_W, GRID_H, MENU_RESOLUTIONS, COL_BG, DENSITY_OPTS, FONT_NAME
from maps import make_map
from themes import THEME_NAMES

def _lerp(a, b, t): return a + (b - a) * t

class MenuGUIScene:
    """
    pygame_gui menu with styled UI, reliable seeded preview (matches game),
    and density slider. Preview redraws whenever inputs change.
    """
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.window_size = screen.get_size()

        # Load themed UI (falls back to default if file missing)
        try:
            self.manager = pygame_gui.UIManager(self.window_size, 'ui_theme.json')
        except Exception:
            self.manager = pygame_gui.UIManager(self.window_size)

        self.font = pygame.font.SysFont(FONT_NAME, 22)
        self.seed = int(time.time())
        self._pending: Optional[Tuple[str, dict]] = None
        self._preview_dirty = True

        self._build_ui()
        self._update_preview()

    def _panel(self, rect, object_id=None, container=None):
        """Create a UIPanel that works on multiple pygame_gui versions."""
        r = pygame.Rect(rect)
        # 1) Try modern signature WITHOUT starting_layer_height
        try:
            return pygame_gui.elements.UIPanel(
                relative_rect=r,
                manager=self.manager,
                container=container,
                object_id=object_id
            )
        except TypeError:
            pass
        # 2) Try older positional order: (rect, manager, starting_layer_height, container)
        try:
            return pygame_gui.elements.UIPanel(r, self.manager, 1, container)
        except TypeError:
            pass
        # 3) Oldest: (rect, manager) or (rect, starting_height, manager) — try both
        try:
            return pygame_gui.elements.UIPanel(r, self.manager)
        except TypeError:
            return pygame_gui.elements.UIPanel(r, 1, self.manager)



    def _build_ui(self):
        W, H = self.window_size
        left_w = 440

        # Compute preview size first
        prev_w = min(560, W - left_w - 72)
        prev_h = int(prev_w * 0.72)

        # Panels (use the version-proof helper)
        self.left = self._panel((24, 24, left_w, H - 48), object_id="#left_panel")
        self.preview = self._panel((left_w + 48, 24, prev_w, prev_h + 60), object_id="#preview_panel")

        # Controls on the left
        y = 16
        def label(text):
            nonlocal y
            pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect(12, y, left_w-24, 24),
                text=text, manager=self.manager, container=self.left, object_id="#section_label")
            y += 26

        def dropdown(opts, start_idx=0):
            nonlocal y
            dd = pygame_gui.elements.UIDropDownMenu(
                options_list=[str(o) for o in opts],
                starting_option=str(opts[start_idx]),
                relative_rect=pygame.Rect(12, y, left_w-24, 40),
                manager=self.manager, container=self.left)
            y += 52
            return dd

        def toggle(text, initial=False):
            nonlocal y
            btn = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(12, y, left_w-24, 40),
                text=f"{text}: {'ON' if initial else 'OFF'}",
                manager=self.manager, container=self.left, object_id="#toggle")
            btn.checked = initial
            y += 52
            return btn

        label("Resolution")
        self.dd_res = pygame_gui.elements.UIDropDownMenu(
            options_list=[f"{w} x {h}" for w, h in MENU_RESOLUTIONS],
            starting_option=f"{MENU_RESOLUTIONS[1][0]} x {MENU_RESOLUTIONS[1][1]}",
            relative_rect=pygame.Rect(12, y, left_w-24, 40),
            manager=self.manager, container=self.left)
        y += 52

        label("Map")
        self.dd_map = dropdown(["Empty","Box","Cross","Rings","Rooms","Maze-ish","Random"], 6)

        label("Random Density")
        self.slider_density = pygame_gui.elements.UIHorizontalSlider(
            relative_rect=pygame.Rect(12, y, left_w-24, 24),
            start_value=50, value_range=(0,100),
            manager=self.manager, container=self.left)
        y += 28
        self.lbl_density = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(12, y, left_w-24, 22),
            text="Normal (0.16)", manager=self.manager, container=self.left)
        y += 36

        label("Theme")
        self.dd_theme = dropdown(THEME_NAMES, 0)

        label("Speed")
        self.dd_speed = dropdown(["Slow","Normal","Fast","Ultra"], 1)

        label("Snakes")
        self.dd_snakes = dropdown([str(n) for n in range(1,9)], 1)

        self.btn_immortal = toggle("Immortal", False)
        self.btn_auto     = toggle("Player Auto", False)

        # Bottom row
        self.btn_reroll = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(12, self.left.get_relative_rect().h - 52, (left_w-36)//2, 40),
            text="Re-roll Map", manager=self.manager, container=self.left, object_id="#primary")
        self.btn_play = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(24 + (left_w-36)//2, self.left.get_relative_rect().h - 52, (left_w-36)//2, 40),
            text="▶  Play", manager=self.manager, container=self.left, object_id="#accent")

        # Preview caption + image
        pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(12, 8, prev_w-24, 26),
            text="Preview", manager=self.manager, container=self.preview, object_id="#preview_title")

        self.prev_surface = pygame.Surface((prev_w-24, prev_h), flags=pygame.SRCALPHA).convert_alpha()
        self.prev_image = pygame_gui.elements.UIImage(
            relative_rect=pygame.Rect(12, 36, prev_w-24, prev_h),
            image_surface=self.prev_surface, manager=self.manager, container=self.preview)



    # ---------- helpers ----------
    def _density_value(self):
        t = self.slider_density.get_current_value() / 100.0
        d = _lerp(0.08, 0.34, t)
        bucket = min(DENSITY_OPTS, key=lambda b: abs(b[1]-d))[0]
        self.lbl_density.set_text(f"{bucket} ({d:.2f})")
        return d
    
    def _txt(self, val) -> str:
        """Return the display text from a pygame_gui dropdown selection (tuple or string)."""
        if isinstance(val, (tuple, list)):
            return "" if not val else str(val[0])
        return str(val)


    def _settings(self):
        import re

        # Resolution: accept ('1100 x 800', ...), '1100 x 800', or anything with digits
        res_val = self.dd_res.selected_option
        res_str = " ".join(str(x) for x in res_val) if isinstance(res_val, (tuple, list)) else str(res_val)
        nums = [int(n) for n in re.findall(r"\d+", res_str)]
        res = (nums[0], nums[1]) if len(nums) >= 2 else (1100, 800)

        # Map / Theme / Speed / Snakes: normalize to plain strings
        map_str   = self._txt(self.dd_map.selected_option).strip()
        theme_str = self._txt(self.dd_theme.selected_option).strip()
        speed_str = self._txt(self.dd_speed.selected_option).strip().lower()
        snakes_str= self._txt(self.dd_snakes.selected_option)

        # Speed mapping, case-insensitive; default to Normal if unknown
        speed_map = {"slow": 280, "normal": 160, "fast": 110, "ultra": 70}
        speed_ms = speed_map.get(speed_str, 160)

        # Snakes: pull first integer from whatever we got
        sn_nums = [int(n) for n in re.findall(r"\d+", snakes_str)]
        num_snakes = sn_nums[0] if sn_nums else 2

        return dict(
            resolution = res,
            map_kind   = map_str,
            map_seed   = self.seed,
            density    = self._density_value(),
            theme      = theme_str,
            speed_ms   = speed_ms,
            num_snakes = num_snakes,
            immortal   = getattr(self.btn_immortal, "checked", False),
            autoplay   = getattr(self.btn_auto, "checked", False),
        )

    def _norm_map_kind(self, name: str) -> str:
        s = str(name).strip().lower()
        aliases = {
            "random": "random",
            "rng": "random",
            "rings": "rings",
            "spiral": "rings",
            "box": "box",
            "border": "box",
            "cross": "cross",
            "rooms": "rooms",
            "maze-ish": "maze",
            "maze": "maze",
            "empty": "empty",
        }
        return aliases.get(s, "random")

    def _preview_walls(self):
        """Try multiple shapes of maps.make_map; fall back to our own random walls."""
        mk = self._norm_map_kind(self._txt(self.dd_map.selected_option))
        W, H = GRID_W, GRID_H
        dens = self._density_value()
        # 1) Try keyword form
        try:
            walls = make_map(mk, W, H, seed=self.seed, density=dens)
            if isinstance(walls, dict) and "walls" in walls:
                return list(walls["walls"])
            if isinstance(walls, tuple) and len(walls) >= 1 and hasattr(walls[0], "__iter__"):
                return list(walls[0])
            if walls:
                return list(walls)
        except TypeError:
            pass
        # 2) Try positional form
        try:
            walls = make_map(mk, W, H, self.seed, dens)
            if isinstance(walls, dict) and "walls" in walls:
                return list(walls["walls"])
            if isinstance(walls, tuple) and len(walls) >= 1 and hasattr(walls[0], "__iter__"):
                return list(walls[0])
            if walls:
                return list(walls)
        except Exception:
            pass
        # 3) Fallback: simple generator
        import random
        rng = random.Random(self.seed)
        walls = []
        if mk == "box":
            for x in range(W): walls += [(x,0),(x,H-1)]
            for y in range(H): walls += [(0,y),(W-1,y)]
        elif mk == "cross":
            cx, cy = W//2, H//2
            for x in range(W): walls.append((x, cy))
            for y in range(H): walls.append((cx, y))
        elif mk == "rings":
            margin = 1
            while margin < min(W,H)//2:
                for x in range(margin, W-margin):
                    walls += [(x, margin), (x, H-1-margin)]
                for y in range(margin, H-margin):
                    walls += [(margin, y), (W-1-margin, y)]
                margin += 3
        elif mk == "rooms":
            for y in range(3, H-3, 5):
                for x in range(2, W-2):
                    if x % 6 != 0: walls.append((x, y))
            for x in range(3, W-3, 7):
                for y in range(2, H-2):
                    if y % 6 != 0: walls.append((x, y))
        elif mk == "maze":
            for y in range(1, H-1):
                for x in range(1, W-1):
                    if (x*y) % 7 == 0: walls.append((x, y))
        elif mk == "random" or mk == "empty":
            p = dens if mk == "random" else 0.0
            for y in range(H):
                for x in range(W):
                    if rng.random() < p: walls.append((x, y))
        return walls


    def _update_preview(self):
        """Redraw preview (same generator + seed + density as the game)."""
        s = self.prev_surface
        s.fill((18,18,18,255))
        tile = max(8, min((s.get_width()-4)//GRID_W, (s.get_height()-4)//GRID_H))
        ox, oy = 2, 2

        # 1) floor
        pygame.draw.rect(s, (22,22,22), (ox, oy, GRID_W*tile, GRID_H*tile), border_radius=6)

        # 2) walls from generator
        walls = self._preview_walls()
        for (wx, wy) in walls:
            pygame.draw.rect(s, (160,160,160),
                            (ox + wx*tile, oy + wy*tile, tile, tile),
                            border_radius=6)


        # 3) grid overlay (thin), to keep the look consistent with gameplay
        grid_col = (60,60,60)
        for x in range(GRID_W+1):
            X = ox + x*tile; pygame.draw.line(s, grid_col, (X, oy), (X, oy+GRID_H*tile))
        for y in range(GRID_H+1):
            Y = oy + y*tile; pygame.draw.line(s, grid_col, (ox, Y), (ox+GRID_W*tile, Y))

        self.prev_image.set_image(self.prev_surface.copy())
        self._preview_dirty = False

    # ---------- scene API ----------
    @property
    def next(self): return self._pending

    def handle(self, event):
        self.manager.process_events(event)
        if event.type == pygame.USEREVENT:
            if event.user_type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == self.btn_reroll:
                    self.seed = (self.seed * 1103515245 + 12345) & 0x7fffffff
                    self._preview_dirty = True
                elif event.ui_element == self.btn_play:
                    self._pending = ("play", self._settings())
                elif event.ui_element == self.btn_immortal:
                    event.ui_element.checked = not event.ui_element.checked
                    event.ui_element.set_text(f"Immortal: {'ON' if event.ui_element.checked else 'OFF'}")
                elif event.ui_element == self.btn_auto:
                    event.ui_element.checked = not event.ui_element.checked
                    event.ui_element.set_text(f"Player Auto: {'ON' if event.ui_element.checked else 'OFF'}")
            elif event.user_type in (pygame_gui.UI_DROP_DOWN_MENU_CHANGED,
                                     pygame_gui.UI_HORIZONTAL_SLIDER_MOVED):
                self._preview_dirty = True

    def update(self, dt_ms):
        self.manager.update(dt_ms/1000.0)

    def draw(self):
        self.screen.fill(COL_BG)
        if self._preview_dirty:
            self._update_preview()  # ensure preview always up-to-date
        self.manager.draw_ui(self.screen)
        pygame.display.flip()
