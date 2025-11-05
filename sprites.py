# sprites.py
import os, pygame, urllib.request
from typing import Tuple, Optional, Dict
from themes import PALETTES, URLS

class SpriteBank:
    def __init__(self, tile:int, theme:str="Classic"):
        self.tile = tile
        self.theme = theme
        self.assets:dict[str, pygame.Surface] = {}

    def ensure(self):
        self.assets.clear()
        # try theme-specific folder first
        if self._load_theme_from_disk(): 
            return
        # then try URLs for this theme
        if self._download_theme():
            if self._load_theme_from_disk(): 
                return
        # fallback: procedural
        self._make_procedural()

    # ---------- loaders ----------
    def _theme_dir(self) -> str:
        return os.path.join("assets", self.theme.lower())

    def _load_theme_from_disk(self) -> bool:
        d = self._theme_dir()
        names = ["head","body","food","wall","floor"]
        if not os.path.isdir(d): 
            return False
        ok = True
        for n in names:
            p = os.path.join(d, f"{n}.png")
            try:
                img = pygame.image.load(p).convert_alpha()
                self.assets[n] = pygame.transform.smoothscale(img, (self.tile, self.tile))
            except Exception:
                ok = False; break
        return ok and len(self.assets)==5

    def _download_theme(self) -> bool:
        urls: Dict[str,str] = URLS.get(self.theme, {})
        if not urls: 
            return False
        d = self._theme_dir()
        os.makedirs(d, exist_ok=True)
        ok = True
        for n, u in urls.items():
            out = os.path.join(d, f"{n}.png")
            if os.path.exists(out): 
                continue
            try:
                urllib.request.urlretrieve(u, out)
            except Exception:
                ok = False
        return ok

    # ---------- procedural ----------
    def _make_procedural(self):
        pal = PALETTES.get(self.theme, PALETTES["Classic"])
        size = self.tile

        def rect2(c1,c2):
            s = pygame.Surface((size,size), pygame.SRCALPHA)
            pygame.draw.rect(s, c1, (0,0,size,size), border_radius=4)
            pygame.draw.rect(s, c2, (2,2,size-4,size-4), border_radius=4)
            return s

        floor = rect2(pal["floor1"], pal["floor2"])
        wall  = rect2(pal["wall1"], pal["wall2"])

        body  = pygame.Surface((size,size), pygame.SRCALPHA)
        pygame.draw.rect(body, pal["body_dark"], (2,2,size-4,size-4), border_radius=6)
        pygame.draw.rect(body, pal["body_light"], (4,4,size-8,size-8), border_radius=6)

        head  = pygame.Surface((size,size), pygame.SRCALPHA)
        pygame.draw.rect(head, pal["head"], (1,1,size-2,size-2), border_radius=6)
        # simple “eye”
        pygame.draw.circle(head, (255,255,255), (int(size*0.72), int(size*0.38)), max(2,size//10))
        pygame.draw.circle(head, (0,0,0), (int(size*0.72), int(size*0.38)), max(1,size//18))

        food  = pygame.Surface((size,size), pygame.SRCALPHA)
        pygame.draw.circle(food, pal["food"], (size//2, size//2), size//3)
        pygame.draw.circle(food, (255,255,255), (size//2-2, size//2-2), size//6)

        self.assets = {"floor":floor,"wall":wall,"body":body,"head":head,"food":food}
