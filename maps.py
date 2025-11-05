# maps.py
from typing import Set, Tuple, List
import random

def make_map(kind: str, w: int, h: int, seed: int | None = None, density: float = 0.16) -> Set[Tuple[int, int]]:
    rnd = random.Random(seed)
    walls: set[Tuple[int, int]] = set()
    if kind == "Empty":
        return walls

    if kind == "Box":
        for x in range(w):
            walls.add((x, 0)); walls.add((x, h - 1))
        for y in range(h):
            walls.add((0, y)); walls.add((w - 1, y))
        return walls

    if kind == "Cross":
        for x in range(w): walls.add((x, h // 2))
        for y in range(h): walls.add((w // 2, y))
        return walls

    if kind == "Rings":
        # Concentric rectangles with 1–2 cell gates per ring to ensure connectivity.
        margins = []
        m = 2
        while m * 2 < min(w, h):
            margins.append(m)
            m += 3
        for idx, margin in enumerate(margins):
            # draw ring
            for x in range(margin, w - margin):
                walls.add((x, margin)); walls.add((x, h - 1 - margin))
            for y in range(margin, h - margin):
                walls.add((margin, y)); walls.add((w - 1 - margin, y))
            # carve 2 gates on different sides, not at corners
            sides = ["N", "S", "E", "W"]
            rnd.shuffle(sides)
            gates = sides[:2]
            for side in gates:
                if side in ("N", "S"):
                    gx = rnd.randint(margin + 1, w - 2 - margin)
                    gy = margin if side == "N" else (h - 1 - margin)
                else:
                    gy = rnd.randint(margin + 1, h - 2 - margin)
                    gx = margin if side == "W" else (w - 1 - margin)
                walls.discard((gx, gy))
                # optional wider opening (helps pathfinding)
                if rnd.random() < 0.35:
                    if side in ("N", "S"):
                        walls.discard((gx + 1, gy))
                    else:
                        walls.discard((gx, gy + 1))
        return walls

    if kind == "Rooms":
        # Place small rooms separated by thin walls; remove walls along L-shaped corridors
        rooms: List[Tuple[int, int, int, int]] = []
        nrooms = 6
        for _ in range(nrooms):
            rw, rh = rnd.randint(4, 7), rnd.randint(3, 6)
            rx = rnd.randint(1, max(1, w - rw - 2))
            ry = rnd.randint(1, max(1, h - rh - 2))
            rooms.append((rx, ry, rw, rh))
        for (rx, ry, rw, rh) in rooms:
            for x in range(rx - 1, rx + rw + 1):
                for y in range(ry - 1, ry + rh + 1):
                    if x in (rx - 1, rx + rw) or y in (ry - 1, ry + rh):
                        walls.add((x, y))
        centers = [(rx + rw // 2, ry + rh // 2) for rx, ry, rw, rh in rooms]
        for i in range(len(centers) - 1):
            x0, y0 = centers[i]; x1, y1 = centers[i + 1]
            for x in range(min(x0, x1), max(x0, x1) + 1): walls.discard((x, y0))
            for y in range(min(y0, y1), max(y0, y1) + 1): walls.discard((x1, y))
        return walls

    if kind == "Maze-ish":
        for y in range(2, h - 2, 2):
            for x in range(1, w - 1):
                if (x + y // 2) % 2 == 0:
                    walls.add((x, y))
        return walls

    if kind == "Random":
        cells = int(w * h * density)
        for _ in range(cells):
            walls.add((rnd.randrange(w), rnd.randrange(h)))
        # keep center spawn clear
        cx, cy = w // 2, h // 2
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                walls.discard((cx + dx, cy + dy))
        return walls

    return walls
