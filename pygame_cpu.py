import random
import pygame as pg


class Image:
    def __init__(self, image: pg.Surface, w: int, h: int) -> None:
        self.position = pg.Vector2(random.randint(0, w), random.randint(0, h))
        self.velocity = pg.Vector2()
        self.direction = pg.Vector2(
            random.uniform(-1, 1), random.uniform(-1, 1)
        ).normalize()

        self.base_image = image
        self.rect = self.base_image.get_rect(center=self.position)

        self.angle = 0
        self.angle_change = random.uniform(0.2, 3.5)

        self.speed = random.uniform(1, 7)

    def update(self, dt: float, bg_rect: pg.Rect) -> None:
        if self.rect.top <= bg_rect.top or self.rect.bottom >= bg_rect.bottom:
            self.direction.y *= -1
        elif self.rect.left <= bg_rect.left or self.rect.right >= bg_rect.right:
            self.direction.x *= -1

        self.angle = (self.angle + self.angle_change * dt) % 360
        self.image = pg.transform.rotate(self.base_image, self.angle)

        self.rect.size = self.image.get_size()

        self.velocity = dt * self.speed * self.direction
        self.position += self.velocity
        self.rect.center = self.position

    def render(self, screen: pg.Surface) -> None:
        screen.blit(self.image, self.rect)


class PygameCPU:
    def __init__(self) -> None:
        pg.init()
        self.window = pg.Window("", (1280, 720))
        self.clock = pg.time.Clock()

        self.screen = self.window.get_surface()
        self.w, self.h = self.screen.get_size()
        self.bg_rect = self.screen.get_rect(topleft=(0, 0))

        self.image = pg.image.load("rifle.png").convert()
        self.image.set_colorkey("white")
        self.image = pg.transform.scale_by(self.image, 2)

        self.images = []

        self.dt = 1
        self.running = True

    def run(self) -> None:
        while self.running:
            self.screen.fill("white")

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

            buttons = pg.mouse.get_pressed()
            if buttons[0]:
                self.images.append(Image(self.image.copy(), self.w, self.h))
            if buttons[2]:
                self.images.pop()

            for image in self.images:
                image.update(self.dt, self.bg_rect)
                image.render(self.screen)

            self.dt = (self.clock.tick() / 1000) * 60
            self.window.flip()

            self.window.title = (
                f"FPS: {self.clock.get_fps():.0f} | Count: {len(self.images)}"
            )

        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = PygameCPU()
    main.run()
    850
