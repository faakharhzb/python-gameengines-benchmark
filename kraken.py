import random
import pykraken as kn


class Texture:
    def __init__(self, texture: kn.Texture, w: int, h: int, scale: float = 1) -> None:
        self.position = kn.Vec2(random.randint(0, w), random.randint(0, h))
        self.velocity = kn.Vec2()
        self.direction = kn.Vec2(random.uniform(-1, 1), random.uniform(-1, 1))
        self.direction.normalize()

        self.base_texture = texture
        self.rect = kn.Rect(0, 0, self.base_texture.width, self.base_texture.height)
        self.rect.center = self.position

        self.angle = 0
        self.angle_change = random.uniform(0.2, 3.5)

        self.speed = random.uniform(1, 7)

        self.transform = kn.Transform(self.position, self.angle, scale)

    def update(self, dt: float, bg_rect: kn.Rect) -> None:
        if self.rect.top <= bg_rect.top or self.rect.bottom >= bg_rect.bottom:
            self.direction.y *= -1
        elif self.rect.left <= bg_rect.left or self.rect.right >= bg_rect.right:
            self.direction.x *= -1

        self.transform.angle = kn.math.to_rad(
            (kn.math.to_deg(self.transform.angle) + self.angle_change * dt) % 360
        )

        self.velocity = dt * self.speed * self.direction
        self.transform.pos += self.velocity

        self.rect = kn.Rect(self.transform.pos, self.base_texture.size)

    def render(self) -> None:
        kn.renderer.draw(self.base_texture, self.transform)


class Kraken:
    def __init__(self) -> None:
        kn.window.create("Kraken", 1280, 720)

        self.w, self.h = kn.window.get_size()
        self.w, self.h = int(self.w), int(self.h)
        self.bg_rect = kn.Rect(0, 0, self.w, self.h)

        self.pa = kn.PixelArray("rifle.png")
        self.pa.color_key = kn.Color((255, 255, 255))
        self.texture = kn.Texture(self.pa)

        self.textures = []

        self.dt = 1

    def run(self) -> None:
        while kn.window.is_open():
            kn.renderer.clear()
            kn.event.poll()

            if kn.mouse.is_pressed(kn.M_LEFT):
                self.textures.append(Texture(self.texture, self.w, self.h, 2))

            elif kn.mouse.is_pressed(kn.M_RIGHT):
                self.textures.pop()

            for texture in self.textures:
                texture.update(self.dt, self.bg_rect)
                texture.render()

            self.dt = kn.time.get_delta() * 60
            kn.renderer.present()

            kn.window.set_title(
                f"FPS: {kn.time.get_fps():.0f} | Count: {len(self.textures)}"
            )


if __name__ == "__main__":
    main = Kraken()
    main.run()
    1150
