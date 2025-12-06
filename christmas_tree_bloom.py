"""
圣诞树 - 高级Bloom发光效果版
使用高斯模糊实现真正的光晕效果
"""

import pygame
import numpy as np
from scipy import ndimage
import math
import random

pygame.init()

WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Merry Christmas")
clock = pygame.time.Clock()


def apply_bloom(surface, intensity=2, blur_radius=15):
    """应用Bloom效果"""
    # 转换为numpy数组
    arr = pygame.surfarray.array3d(surface).astype(np.float32)

    # 提取高亮部分
    threshold = 100
    bright = np.maximum(arr - threshold, 0)

    # 高斯模糊
    blurred = np.zeros_like(bright)
    for i in range(3):
        blurred[:, :, i] = ndimage.gaussian_filter(bright[:, :, i], sigma=blur_radius)

    # 叠加
    result = arr + blurred * intensity
    result = np.clip(result, 0, 255).astype(np.uint8)

    return pygame.surfarray.make_surface(result)


def create_glow_texture(size, color, falloff=2):
    """创建发光纹理"""
    surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    center = size

    for r in range(size, 0, -1):
        alpha = int(255 * (r / size) ** falloff)
        ratio = r / size
        c = tuple(int(v * ratio) for v in color[:3])
        pygame.draw.circle(surf, (*c, alpha), (center, center), r)

    return surf


class SpiralTree:
    def __init__(self, cx, cy):
        self.cx = cx
        self.cy = cy
        self.progress = 0
        self.speed = 0.004
        self.done = False

        self.points = []
        self.decorations = []

        # 预计算发光纹理
        self.glow_small = create_glow_texture(20, (255, 200, 50), 1.5)
        self.glow_large = create_glow_texture(60, (255, 220, 100), 2)
        self.star_glow = create_glow_texture(150, (255, 255, 200), 1)

    def get_point(self, t):
        """获取螺旋点"""
        turns = 6.5
        base_r = 160
        height = 480

        angle = t * turns * 2 * math.pi
        r = base_r * (1 - t ** 0.85 * 0.96)

        x = self.cx + math.cos(angle) * r
        y = self.cy + height * 0.45 - t * height

        return x, y

    def update(self):
        if self.progress < 1:
            for _ in range(4):
                if self.progress < 1:
                    self.points.append(self.get_point(self.progress))

                    if random.random() < 0.025 and self.progress < 0.92:
                        x, y = self.points[-1]
                        self.decorations.append({
                            'pos': (x, y),
                            'color': random.choice([
                                (255, 50, 50), (50, 255, 80), (80, 150, 255),
                                (255, 220, 50), (255, 100, 200), (100, 255, 255)
                            ]),
                            'size': random.randint(6, 12)
                        })

                    self.progress += self.speed

            if self.progress >= 1:
                self.done = True

    def draw(self, surface, frame):
        if len(self.points) < 2:
            return

        # 绘制螺旋线
        for i in range(len(self.points) - 1):
            t = i / max(1, len(self.points) - 1)

            x1, y1 = self.points[i]
            x2, y2 = self.points[i + 1]

            # 颜色渐变
            brightness = 0.5 + t * 0.5
            color = (
                int(255 * brightness),
                int(180 * brightness),
                int(40 * brightness)
            )

            width = max(2, int(5 * (1 - t * 0.7)))

            # 绘制主线
            pygame.draw.line(surface, color, (x1, y1), (x2, y2), width)

            # 每隔几个点绘制发光
            if i % 3 == 0:
                surface.blit(self.glow_small, (x1 - 20, y1 - 20), special_flags=pygame.BLEND_ADD)

        # 绘制画笔头
        if not self.done and self.points:
            x, y = self.points[-1]
            surface.blit(self.glow_large, (x - 60, y - 60), special_flags=pygame.BLEND_ADD)
            pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), 5)

        # 装饰球
        for d in self.decorations:
            x, y = d['pos']
            color = d['color']
            size = d['size']

            # 发光
            glow = create_glow_texture(size + 10, color, 1.5)
            surface.blit(glow, (x - size - 10, y - size - 10), special_flags=pygame.BLEND_ADD)

            pygame.draw.circle(surface, color, (int(x), int(y)), size)
            pygame.draw.circle(surface, (255, 255, 255), (int(x) - 2, int(y) - 2), size // 3)

        # 星星
        if self.done:
            self.draw_star(surface, frame)

    def draw_star(self, surface, frame):
        x = self.cx
        y = self.cy - 260

        # 大光晕
        surface.blit(self.star_glow, (x - 150, y - 150), special_flags=pygame.BLEND_ADD)

        # 光芒
        pulse = 1 + math.sin(frame * 0.08) * 0.3
        for i in range(24):
            angle = i * 15 + frame * 0.3
            length = (100 if i % 3 == 0 else 60 if i % 3 == 1 else 40) * pulse

            rad = math.radians(angle)
            ex = x + math.cos(rad) * length
            ey = y + math.sin(rad) * length

            width = 3 if i % 3 == 0 else 2
            pygame.draw.line(surface, (255, 255, 220), (x, y), (ex, ey), width)

        # 中心
        pygame.draw.circle(surface, (255, 255, 255), (x, y), 15)

    def draw_sparkles(self, surface, frame):
        if not self.done:
            return

        for i in range(0, len(self.points), 10):
            x, y = self.points[i]
            b = (math.sin(frame * 0.12 + i * 0.2) + 1) / 2
            if b > 0.6:
                size = int(2 + b * 3)
                pygame.draw.circle(surface, (255, 255, 220), (int(x), int(y)), size)


def draw_text(surface, cx, cy, alpha=255):
    try:
        font1 = pygame.font.SysFont('georgia', 52, italic=True)
    except:
        font1 = pygame.font.Font(None, 52)

    text1 = font1.render("Merry Christmas", True, (210, 180, 90))
    r1 = text1.get_rect(center=(cx, cy + 290))
    surface.blit(text1, r1)

    try:
        font2 = pygame.font.SysFont('simsun', 32)
        text2 = font2.render("圣诞快乐", True, (230, 200, 110))
        r2 = text2.get_rect(center=(cx, cy + 340))
        surface.blit(text2, r2)
    except:
        pass


def main():
    cx, cy = WIDTH // 2, HEIGHT // 2 + 20

    tree = SpiralTree(cx, cy)
    frame = 0
    text_frame = 0

    # 渲染缓冲
    render_surface = pygame.Surface((WIDTH, HEIGHT))

    print("🎄 高级Bloom圣诞树动画")
    print("按 R 重新绘制 | 按 ESC 退出")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    tree = SpiralTree(cx, cy)
                    frame = 0
                    text_frame = 0

        # 清屏
        render_surface.fill((8, 18, 35))

        tree.update()
        tree.draw(render_surface, frame)
        tree.draw_sparkles(render_surface, frame)

        if tree.done:
            text_frame += 1
            draw_text(render_surface, cx, cy)

        # 应用Bloom效果
        try:
            bloomed = apply_bloom(render_surface, intensity=1.5, blur_radius=12)
            screen.blit(bloomed, (0, 0))
        except:
            screen.blit(render_surface, (0, 0))

        pygame.display.flip()
        clock.tick(60)
        frame += 1

    pygame.quit()


if __name__ == "__main__":
    main()
