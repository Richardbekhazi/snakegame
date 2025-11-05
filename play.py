# play.py
import pygame
from typing import List, Tuple, Set
from config import *
from core import Snake, bfs_next, wrap, DIRS
from core import random_empty_cell as rand_empty
from sprites import SpriteBank
from maps import make_map
from widgets import Button
import collections

class PlayScene:
    def __init__(self, screen: pygame.Surface, settings: dict):
        self.screen = screen
        self.font = pygame.font.SysFont(FONT_NAME, 22)
        self.clock = pygame.time.Clock()
        self.settings = settings
        self.grid_w, self.grid_h = GRID_W, GRID_H
        self.speed_ms = settings["speed_ms"]
        self.autoplay = settings["autoplay"]
        self.immortal = settings["immortal"]
        self._build_world()

    def _tile_for_resolution(self, w, h):
        tw = (w - 2 * BORDER) // self.grid_w
        th = (h - HUD_H - 2 * BORDER) // self.grid_h
        return max(12, min(tw, th))

    def _build_world(self):
        W, H = self.settings["resolution"]
        self.tiles = self._tile_for_resolution(*self.settings["resolution"])
        pygame.display.set_caption("Snake — Playing")
        self.screen = pygame.display.set_mode((W, H))

        self.sprites = SpriteBank(self.tiles, theme=self.settings["theme"])
        self.sprites.ensure()

        self.grid_rect = pygame.Rect(BORDER, BORDER, self.tiles * self.grid_w, self.tiles * self.grid_h)
        self.rnd = __import__("random").Random(self.settings["map_seed"])

        self.walls = make_map(
            self.settings["map_kind"],
            self.grid_w, self.grid_h,
            seed=self.settings["map_seed"],
            density=self.settings.get("density", 0.16),
        )

        self.snakes: List[Snake] = []
        centers = [
            (self.grid_w // 2, self.grid_h // 2),
            (self.grid_w // 3, self.grid_h // 3),
            (self.grid_w * 2 // 3, self.grid_h // 3),
            (self.grid_w // 3, self.grid_h * 2 // 3),
            (self.grid_w * 2 // 3, self.grid_h * 2 // 3),
        ]
        n = self.settings["num_snakes"]
        for i in range(n):
            s = Snake(PALETTES[i % len(PALETTES)], is_human=(i == 0))
            cx, cy = centers[i % len(centers)]
            s.body = [(cx - 2, cy), (cx - 1, cy), (cx, cy)]
            self.snakes.append(s)

        self.food = self._spawn_food_reachable()

        x = BORDER; y = BORDER + self.tiles * self.grid_h + 12
        self.btn_mode   = Button((x, y, 160, 36), "Mode: Auto" if self.autoplay else "Mode: Manual", self._toggle_mode)
        self.btn_splus  = Button((x + 170, y, 110, 36), "Speed +", self._speed_up)
        self.btn_sminus = Button((x + 290, y, 110, 36), "Speed -", self._speed_down)
        self.btn_add    = Button((x + 410, y, 120, 36), "Add Snake", self._add_snake)
        self.btn_rem    = Button((x + 540, y, 120, 36), "Remove", self._remove_snake)
        self.btn_menu   = Button((x + 670, y, 120, 36), "Back", self._back_to_menu)
        self.buttons = [self.btn_mode, self.btn_splus, self.btn_sminus, self.btn_add, self.btn_rem, self.btn_menu]

        self.accum = 0
        self.next_scene = None

    # ---------- buttons ----------
    def _toggle_mode(self):
        self.autoplay = not self.autoplay
        self.btn_mode.label = "Mode: Auto" if self.autoplay else "Mode: Manual"
    def _speed_up(self):   self.speed_ms = max(MIN_SPEED_MS, self.speed_ms - SPEED_DELTA)
    def _speed_down(self): self.speed_ms = min(MAX_SPEED_MS, self.speed_ms + SPEED_DELTA)
    def _add_snake(self):
        if len(self.snakes) >= 12: return
        s = Snake(PALETTES[len(self.snakes) % len(PALETTES)], is_human=False)
        cx, cy = (self.grid_w // 2 + len(self.snakes)) % self.grid_w, self.grid_h // 2
        s.body = [(cx - 2, cy), (cx - 1, cy), (cx, cy)]
        self.snakes.append(s)
    def _remove_snake(self):
        if len(self.snakes) > 1: self.snakes.pop()
    def _back_to_menu(self): self.next_scene = ("menu", {})

    # ---------- reachability-aware food ----------
    def _occupied(self) -> Set[Tuple[int,int]]:
        occ = set(self.walls)
        for s in self.snakes: occ.update(s.body)
        return occ

    def _flood_from(self, start: Tuple[int,int], blocked: Set[Tuple[int,int]]) -> Set[Tuple[int,int]]:
        """Cells reachable from start without crossing walls or current bodies."""
        seen = set()
        q = collections.deque([start])
        while q:
            x,y = q.popleft()
            if (x,y) in seen: continue
            seen.add((x,y))
            for dx,dy in DIRS:
                nx,ny = x+dx, y+dy
                if self.immortal:
                    nx,ny = wrap(nx,ny,self.grid_w,self.grid_h)
                else:
                    if nx<0 or nx>=self.grid_w or ny<0 or ny>=self.grid_h: continue
                if (nx,ny) in blocked: continue
                if (nx,ny) not in seen: q.append((nx,ny))
        return seen

    def _spawn_food_reachable(self) -> Tuple[int,int]:
        blocked = self._occupied()
        reachable = set()
        for s in self.snakes:
            if s.body:
                reachable |= self._flood_from(s.head, blocked)
        candidates = [c for c in reachable if c not in blocked]
        if candidates:
            return self.rnd.choice(candidates)
        # fallback (very rare)
        return rand_empty(blocked, self.grid_w, self.grid_h, self.rnd)

    # ---------- input ----------
    @property
    def next(self): return self.next_scene

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self._back_to_menu()
            elif event.key in (pygame.K_UP, pygame.K_w):    self._set_human_dir(0,-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):  self._set_human_dir(0, 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):  self._set_human_dir(-1,0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d): self._set_human_dir(1, 0)
        if event.type == pygame.MOUSEBUTTONDOWN:
            for b in self.buttons: b.handle(event)

    def _set_human_dir(self, dx, dy):
        h = self.snakes[0]
        cx, cy = h.dir
        if (dx, dy) != (-cx, -cy): h.dir = (dx, dy)

    # ---------- update ----------
    def update(self, dt):
        self.accum += dt
        if self.accum < self.speed_ms: return
        self.accum = 0

        occ = set(self.walls)
        for s in self.snakes: occ.update(s.body)

        proposals = []
        for s in self.snakes:
            if s.is_human and not self.autoplay:
                dx, dy = s.dir
            else:
                dx, dy = self._ai_dir(s); s.dir = (dx, dy)

            nx, ny = s.head[0] + dx, s.head[1] + dy
            if self.immortal: nx, ny = wrap(nx, ny, self.grid_w, self.grid_h)

            dead = False
            if not self.immortal:
                if nx < 0 or nx >= self.grid_w or ny < 0 or ny >= self.grid_h: dead = True
                elif (nx, ny) in occ and (nx, ny) != s.body[0]: dead = True
            proposals.append((s, (nx, ny), dead))

        for s, (nx, ny), dead in proposals:
            if dead:
                s.body = s.body[-1:]  # small corpse marker
                continue
            s.body.append((nx, ny))
            if (nx, ny) == self.food:
                s.score += 1
                self.food = self._spawn_food_reachable()
            else:
                if s.body: s.body.pop(0)

    def _ai_dir(self, s: Snake):
        occ = set(self.walls)
        for t in self.snakes: occ.update(t.body)
        if s.body: occ.discard(s.body[0])
        step = bfs_next(s.head, self.food, occ, self.grid_w, self.grid_h, self.immortal)
        if step: return (step[0] - s.head[0], step[1] - s.head[1])
        # fallback heuristics
        dx, dy = s.dir
        nx, ny = s.head[0] + dx, s.head[1] + dy
        if self.immortal: nx, ny = wrap(nx, ny, self.grid_w, self.grid_h)
        if ((0 <= nx < self.grid_w and 0 <= ny < self.grid_h) or self.immortal) and (nx, ny) not in occ:
            return dx, dy
        for dx, dy in DIRS:
            nx, ny = s.head[0] + dx, s.head[1] + dy
            if self.immortal: nx, ny = wrap(nx, ny, self.grid_w, self.grid_h)
            if ((0 <= nx < self.grid_w and 0 <= ny < self.grid_h) or self.immortal) and (nx, ny) not in occ:
                return dx, dy
        return s.dir

    # ---------- draw ----------
    def draw(self):
        g = self.screen
        g.fill(COL_BG)
        floor = self.sprites.assets.get("floor"); wall = self.sprites.assets.get("wall")

        for y in range(self.grid_h):
            for x in range(self.grid_w):
                px = BORDER + x * self.tiles; py = BORDER + y * self.tiles
                if floor: g.blit(floor, (px, py))
                else: pygame.draw.rect(g, (24,24,24), (px, py, self.tiles, self.tiles))
                if (x, y) in self.walls:
                    if wall: g.blit(wall, (px, py))
                    else: pygame.draw.rect(g, (90,90,90), (px, py, self.tiles, self.tiles))

        for x in range(self.grid_w + 1):
            X = BORDER + x * self.tiles
            pygame.draw.line(g, COL_GRID, (X, BORDER), (X, BORDER + self.tiles * self.grid_h))
        for y in range(self.grid_h + 1):
            Y = BORDER + y * self.tiles
            pygame.draw.line(g, COL_GRID, (BORDER, Y), (BORDER + self.tiles * self.grid_w, Y))

        fx, fy = self.food
        px = BORDER + fx * self.tiles; py = BORDER + fy * self.tiles
        food = self.sprites.assets.get("food")
        if food: g.blit(food, (px, py))
        else: pygame.draw.circle(g, COL_FOOD, (px + self.tiles // 2, py + self.tiles // 2), self.tiles // 3)

        head = self.sprites.assets.get("head"); body = self.sprites.assets.get("body")
        for s in self.snakes:
            bcol = tuple(int(c * 0.75) for c in s.color)
            for (x, y) in s.body[:-1]:
                px = BORDER + x * self.tiles; py = BORDER + y * self.tiles
                if body: g.blit(body, (px, py))
                else: pygame.draw.rect(g, bcol, (px + 2, py + 2, self.tiles - 4, self.tiles - 4), border_radius=6)
            hx, hy = s.head
            px = BORDER + hx * self.tiles; py = BORDER + hy * self.tiles
            if head: g.blit(head, (px, py))
            else: pygame.draw.rect(g, s.color, (px + 1, py + 1, self.tiles - 2, self.tiles - 2), border_radius=6)

        for b in self.buttons: b.draw(g, self.font)
        sx = BORDER; sy = BORDER + self.tiles * self.grid_h + 52
        for i, s in enumerate(self.snakes, 1):
            t = self.font.render(f"P{i}{'' if s.is_human else ' (AI)'}: {s.score}", True, s.color)
            g.blit(t, (sx, sy)); sx += t.get_width() + 16
        pygame.display.flip()
