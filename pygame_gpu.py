import random
import pygame as pg
from pygame._sdl2 import video


class Texture:
    def __init__(self, texture: video.Texture, w: int, h: int) -> None:
        self.position = pg.Vector2(random.randint(0, w), random.randint(0, h))
        self.velocity = pg.Vector2()
        self.direction = pg.Vector2(
            random.uniform(-1, 1), random.uniform(-1, 1)
        ).normalize()

        self.base_texture = texture
        self.rect = pg.Rect(0, 0, self.base_texture.width, self.base_texture.height)
        self.rect.center = self.position

        self.angle = 0
        self.angle_change = random.uniform(0.2, 3.5)

        self.speed = random.uniform(1, 7)

    def update(self, dt: float, bg_rect: pg.Rect) -> None:
        if self.rect.top <= bg_rect.top or self.rect.bottom >= bg_rect.bottom:
            self.direction.y *= -1
        elif self.rect.left <= bg_rect.left or self.rect.right >= bg_rect.right:
            self.direction.x *= -1

        self.angle = (self.angle + self.angle_change * dt) % 360

        self.rect.size = (self.base_texture.width, self.base_texture.height)

        self.velocity = dt * self.speed * self.direction
        self.position += self.velocity
        self.rect.center = self.position

    def render(self, bg_rect: pg.Rect) -> None:
        self.base_texture.draw(self.rect, bg_rect, self.angle)


class PygameGPU:
    def __init__(self) -> None:
        pg.init()
        self.window = pg.Window("", (1280, 720))
        self.renderer = video.Renderer(self.window)
        self.clock = pg.time.Clock()

        self.w, self.h = self.window.size
        self.bg_rect = pg.Rect(0, 0, self.w, self.h)

        self.image = pg.image.load("rifle.png")
        self.image.set_colorkey("white")
        self.image = pg.transform.scale_by(self.image, 2)

        self.texture = video.Texture.from_surface(self.renderer, self.image)

        self.textures = []

        self.dt = 1
        self.running = True

    def run(self) -> None:
        while self.running:
            self.renderer.clear()

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

            buttons = pg.mouse.get_pressed()
            if buttons[0]:
                self.textures.append(Texture(self.texture, self.w, self.h))
            if buttons[2]:
                self.textures.pop()

            for texture in self.textures:
                texture.update(self.dt, self.bg_rect)
                texture.render(self.bg_rect)

            self.dt = (self.clock.tick() / 1000) * 60
            self.renderer.present()

            self.window.title = (
                f"FPS: {self.clock.get_fps():.0f} | Count: {len(self.textures)}"
            )

        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = PygameGPU()
    main.run()
    17500
