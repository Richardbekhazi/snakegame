# game.py
import pygame
from menu_gui import MenuGUIScene   # <-- fixed
from play import PlayScene

class App:
    def __init__(self, start_size=(1100,800)):
        pygame.init()
        self.screen = pygame.display.set_mode(start_size)
        self.clock = pygame.time.Clock()
        self.scene = MenuGUIScene(self.screen)  # <-- use GUI menu

    def run(self):
        while True:
            dt = self.clock.tick(120)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); raise SystemExit
                self.scene.handle(e)
            self.scene.update(dt)
            self.scene.draw()
            nxt = getattr(self.scene, "next", None)
            if nxt:
                tag, payload = nxt
                if tag == "play":
                    self.scene = PlayScene(self.screen, payload)
                elif tag == "menu":
                    self.scene = MenuGUIScene(self.screen)
