# core.py
from collections import deque
from dataclasses import dataclass
from typing import List, Tuple, Iterable, Set

DIRS = [(1,0), (-1,0), (0,1), (0,-1)]

def wrap(x:int, y:int, w:int, h:int) -> Tuple[int,int]:
    return x % w, y % h

def neighbors(x:int, y:int) -> Iterable[Tuple[int,int]]:
    for dx,dy in DIRS:
        yield x+dx, y+dy

def bfs_next(start:Tuple[int,int], goal:Tuple[int,int], blocked:Set[Tuple[int,int]],
             w:int, h:int, immortal:bool=False):
    """Return next grid cell on shortest path; None if no path."""
    if start == goal: return start
    q = deque([start]); prev = {start:None}
    while q:
        cx,cy = q.popleft()
        for nx,ny in neighbors(cx,cy):
            if immortal: nx,ny = wrap(nx,ny,w,h)
            if not immortal and (nx<0 or nx>=w or ny<0 or ny>=h): continue
            if (nx,ny) in blocked or (nx,ny) in prev: continue
            prev[(nx,ny)] = (cx,cy)
            if (nx,ny) == goal:
                step = (nx,ny)
                while prev[step] != start:
                    step = prev[step]
                return step
            q.append((nx,ny))
    return None

def random_empty_cell(occupied:Set[Tuple[int,int]], w:int, h:int, rnd) -> Tuple[int,int]:
    for _ in range(10000):
        p = (rnd.randrange(w), rnd.randrange(h))
        if p not in occupied: return p
    return (0,0)  # fallback

@dataclass
class Snake:
    color: Tuple[int,int,int]
    is_human: bool = False
    body: List[Tuple[int,int]] = None
    dir: Tuple[int,int] = (1,0)
    score: int = 0

    @property
    def head(self): return self.body[-1] if self.body else (0,0)
