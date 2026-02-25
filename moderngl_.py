import math
import random
import pygame as pg
import moderngl as mgl
import numpy as np
from pygame.typing import Point


VERTEX_SHADER = """
#version 330 core

in vec2 vert;
in vec2 texcoord;

uniform vec2 position;
uniform float rotation;

out vec2 uvs;

void main() {
    float s = sin(rotation);
    float c = cos(rotation);

    mat2 rot = mat2(
        c, -s,
        s,  c
    );

    vec2 vert = rot * vert;

    uvs = texcoord;
    gl_Position = vec4(vert + position, 0.0, 1.0);
}
"""
FRAGMENT_SHADER = """
#version 330 core

uniform sampler2D tex;

in vec2 uvs;

out vec4 f_colour;

void main() {
    f_colour = vec4(texture(tex, uvs));
}

"""


class Texture:
    def __init__(self, texture: mgl.Texture, w: int, h: int) -> None:
        self.position = pg.Vector2(random.randint(0, w), random.randint(0, h))
        self.velocity = pg.Vector2()
        self.direction = pg.Vector2(
            random.uniform(-1, 1), random.uniform(-1, 1)
        ).normalize()

        self.texture = texture
        self.rect = pg.Rect((0, 0), self.texture.size)

        self.angle = 0
        self.angle_change = random.uniform(0.2, 3.5)

        self.speed = random.uniform(1, 7)

        self.w, self.h = w, h

    def update(self, dt: float, bg_rect: pg.Rect) -> None:
        if self.rect.top <= bg_rect.top or self.rect.bottom >= bg_rect.bottom:
            self.direction.y *= -1
        elif self.rect.left <= bg_rect.left or self.rect.right >= bg_rect.right:
            self.direction.x *= -1

        self.angle = (self.angle + self.angle_change * dt) % 360

        self.rect.size = self.texture.size

        self.velocity = dt * self.speed * self.direction
        self.position += self.velocity
        self.rect.center = self.position

    def get_coors(self, position: pg.Vector2) -> Point:
        x = (position.x / self.w) * 2.0 - 1.0
        y = 1 - (position.y / self.h) * 2.0

        return x, y

    def render(self, program: mgl.Program, vertex_array: mgl.VertexArray) -> None:
        self.texture.use()
        program["tex"] = 0
        program["position"] = self.get_coors(self.position)
        program["rotation"] = math.radians(self.angle)
        vertex_array.render(mgl.TRIANGLE_STRIP)


class ModernGL:
    def __init__(self) -> None:
        pg.init()
        self.screen = pg.display.set_mode((1280, 720), pg.OPENGL | pg.DOUBLEBUF)

        self.w, self.h = self.screen.get_size()
        self.bg_rect = self.screen.get_rect(topleft=(0, 0))

        self.clock = pg.Clock()

        self.ctx = mgl.create_context()

        self.image = pg.image.load("rifle.png").convert()
        self.image.set_colorkey("white")
        self.image = pg.transform.scale_by(self.image, 2)

        self.texture = self.ctx.texture(
            self.image.get_size(), 4, self.image.get_view("1")
        )
        self.texture.filter = (mgl.NEAREST, mgl.NEAREST)
        self.texture.swizzle = "BGRA"

        self.scale_x = self.texture.width / self.w
        self.scale_y = self.texture.height / self.h

        self.quad_buffer = self.ctx.buffer(
            np.array(
                [
                    -self.scale_x,
                    self.scale_y,
                    0.0,
                    0.0,
                    self.scale_x,
                    self.scale_y,
                    1.0,
                    0.0,
                    -self.scale_x,
                    -self.scale_y,
                    0.0,
                    1.0,
                    self.scale_x,
                    -self.scale_y,
                    1.0,
                    1.0,
                ],
                np.float32,
            ).tobytes()
        )

        self.program = self.ctx.program(VERTEX_SHADER, FRAGMENT_SHADER)
        self.vertex_array = self.ctx.vertex_array(
            self.program,
            [(self.quad_buffer, "2f 2f", "vert", "texcoord")],
        )

        self.textures = []

        self.dt = 1
        self.running = True

    def run(self) -> None:
        while self.running:
            self.ctx.clear()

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
                texture.render(self.program, self.vertex_array)

            pg.display.flip()

            self.dt = (self.clock.tick() / 1000) * 60

            pg.display.set_caption(
                f"FPS: {self.clock.get_fps():.0f} | Count: {len(self.textures)}"
            )

        self.vertex_array.release()
        pg.quit()
        raise SystemExit


if __name__ == "__main__":
    main = ModernGL()
    main.run()
    3300
