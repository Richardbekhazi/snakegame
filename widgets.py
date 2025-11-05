# widgets.py
import pygame
from config import COL_BTN, COL_BTN_HI, COL_FRAME, COL_TEXT

class Button:
    def __init__(self, rect, label, action):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
    def draw(self, surf, font):
        mp = pygame.mouse.get_pos()
        col = COL_BTN_HI if self.rect.collidepoint(mp) else COL_BTN
        pygame.draw.rect(surf, col, self.rect, border_radius=8)
        pygame.draw.rect(surf, COL_FRAME, self.rect, 2, border_radius=8)
        surf.blit(font.render(self.label, True, COL_TEXT), 
                  font.render(self.label, True, COL_TEXT).get_rect(center=self.rect.center))
    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.action()

class Stepper:
    def __init__(self, rect, label, options, idx=0, on_change=None):
        self.rect = pygame.Rect(rect); self.label = label
        self.options = options; self.i = idx; self.on_change = on_change
        self.left = pygame.Rect(self.rect.x, self.rect.y, 36, self.rect.h)
        self.right= pygame.Rect(self.rect.right-36, self.rect.y, 36, self.rect.h)
    @property
    def value(self): return self.options[self.i]
    def draw(self, surf, font):
        pygame.draw.rect(surf, COL_BTN, self.rect, border_radius=8)
        pygame.draw.rect(surf, COL_FRAME, self.rect, 2, border_radius=8)
        for r,sym in [(self.left,"◀"),(self.right,"▶")]:
            mp=pygame.mouse.get_pos()
            pygame.draw.rect(surf, COL_BTN_HI if r.collidepoint(mp) else COL_BTN, r, border_radius=8)
            t=font.render(sym,True,COL_TEXT); surf.blit(t,t.get_rect(center=r.center))
        lab=font.render(self.label,True,COL_TEXT); val=font.render(str(self.value),True,COL_TEXT)
        surf.blit(lab,(self.rect.x+44,self.rect.y+6))
        surf.blit(val,(self.rect.right-44-val.get_width(),self.rect.y+6))
    def handle(self, event):
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            if self.left.collidepoint(event.pos):
                self.i=(self.i-1)%len(self.options); self.on_change and self.on_change(self.value)
            elif self.right.collidepoint(event.pos):
                self.i=(self.i+1)%len(self.options); self.on_change and self.on_change(self.value)

class Toggle:
    def __init__(self, rect, label, initial=False, on_change=None):
        self.rect=pygame.Rect(rect); self.label=label; self.value=initial; self.on_change=on_change
    def draw(self, surf, font):
        pygame.draw.rect(surf, COL_BTN, self.rect, border_radius=8)
        pygame.draw.rect(surf, COL_FRAME, self.rect, 2, border_radius=8)
        t=font.render(f"{self.label}: {'ON' if self.value else 'OFF'}",True,COL_TEXT)
        surf.blit(t,t.get_rect(center=self.rect.center))
    def handle(self, event):
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and self.rect.collidepoint(event.pos):
            self.value=not self.value; self.on_change and self.on_change(self.value)
