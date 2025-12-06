"""
赛博圣诞树 - 高级粒子特效版
模仿截图中的流光效果
"""

import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 900, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Cyber Christmas Tree")
clock = pygame.time.Clock()

# 发光层
glow_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
bloom_layer = pygame.Surface((WIDTH // 2, HEIGHT // 2), pygame.SRCALPHA)


class FlowingParticle:
    """沿树螺旋上升的流动粒子"""
    def __init__(self, tree_height=400):
        self.tree_height = tree_height
        self.reset()

    def reset(self):
        self.progress = random.uniform(0, 0.1)  # 从底部开始
        self.angle = random.uniform(0, math.pi * 2)
        self.spiral_speed = random.uniform(2, 4)  # 旋转速度
        self.rise_speed = random.uniform(0.003, 0.008)  # 上升速度
        self.radius_offset = random.uniform(-15, 15)
        self.size = random.uniform(2, 5)
        self.brightness = random.uniform(0.7, 1.0)
        self.color_type = random.choices(
            ['gold', 'orange', 'white', 'red', 'cyan'],
            weights=[40, 25, 20, 10, 5]
        )[0]

    def update(self):
        self.progress += self.rise_speed
        self.angle += self.spiral_speed * 0.02

        if self.progress > 1:
            self.reset()

    def get_pos(self, cx, base_y):
        # 树形轮廓 - 抛物线形状
        t = self.progress
        base_radius = 140 * (1 - t) ** 0.7  # 底宽顶窄
        radius = base_radius + self.radius_offset * (1 - t)

        x = cx + math.cos(self.angle) * radius
        y = base_y - t * self.tree_height

        return x, y

    def get_color(self):
        colors = {
            'gold': (255, 200, 50),
            'orange': (255, 150, 30),
            'white': (255, 255, 220),
            'red': (255, 100, 80),
            'cyan': (100, 255, 255),
        }
        base = colors[self.color_type]
        # 顶部更亮
        brightness = self.brightness * (0.6 + self.progress * 0.4)
        return tuple(min(255, int(c * brightness)) for c in base)


class GlowParticle:
    """固定位置的发光粒子（树身填充）"""
    def __init__(self, cx, base_y, tree_height):
        self.cx = cx
        self.base_y = base_y
        self.tree_height = tree_height

        # 随机位置在树形内
        self.height_ratio = random.uniform(0, 1)
        max_radius = 140 * (1 - self.height_ratio) ** 0.7
        self.radius = random.uniform(0, max_radius * 0.9)
        self.angle = random.uniform(0, math.pi * 2)

        self.phase = random.uniform(0, math.pi * 2)
        self.twinkle_speed = random.uniform(0.03, 0.08)
        self.size = random.uniform(1.5, 4)
        self.color = random.choice([
            (255, 200, 50),
            (255, 180, 30),
            (255, 220, 100),
            (255, 150, 50),
            (255, 100, 50),
            (200, 255, 150),
            (255, 80, 80),
            (100, 200, 255),
        ])

    def update(self):
        self.phase += self.twinkle_speed
        self.angle += 0.005

    def get_pos(self):
        x = self.cx + math.cos(self.angle) * self.radius
        y = self.base_y - self.height_ratio * self.tree_height
        return x, y

    def draw(self, surface, glow_surf):
        x, y = self.get_pos()
        brightness = (math.sin(self.phase) + 1) / 2
        size = self.size * (0.5 + brightness * 0.5)
        color = tuple(int(c * (0.4 + brightness * 0.6)) for c in self.color)

        if brightness > 0.5:
            glow_color = (*color, int(60 * brightness))
            pygame.draw.circle(glow_surf, glow_color, (int(x), int(y)), int(size * 4))

        pygame.draw.circle(surface, color, (int(x), int(y)), int(size))


class TrailParticle:
    """拖尾粒子"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vy = random.uniform(-2, -0.5)
        self.vx = random.uniform(-0.5, 0.5)
        self.life = random.randint(15, 30)
        self.max_life = self.life
        self.color = color
        self.size = random.uniform(1, 2.5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy *= 0.95
        self.life -= 1
        return self.life > 0

    def draw(self, surface):
        alpha = self.life / self.max_life
        size = self.size * alpha
        color = tuple(int(c * alpha) for c in self.color)
        if size > 0.5:
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(size))


class Firework:
    """烟花"""
    def __init__(self, x, y):
        self.particles = []
        colors = random.choice([
            [(255, 220, 80), (255, 180, 50), (255, 255, 150)],
            [(255, 100, 100), (255, 150, 120), (255, 200, 180)],
            [(100, 180, 255), (150, 200, 255), (200, 230, 255)],
            [(255, 120, 200), (255, 180, 230), (255, 220, 240)],
        ])

        for _ in range(random.randint(60, 100)):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(3, 10)
            self.particles.append({
                'x': x, 'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color': random.choice(colors),
                'life': random.randint(50, 90),
                'max_life': 90,
                'size': random.uniform(2, 4),
            })

    def update(self):
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.12
            p['vx'] *= 0.98
            p['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]
        return len(self.particles) > 0

    def draw(self, surface, glow_surf):
        for p in self.particles:
            alpha = p['life'] / p['max_life']
            size = p['size'] * alpha
            color = tuple(int(c * alpha) for c in p['color'])

            glow_color = (*color, int(80 * alpha))
            pygame.draw.circle(glow_surf, glow_color, (int(p['x']), int(p['y'])), int(size * 4))
            pygame.draw.circle(surface, color, (int(p['x']), int(p['y'])), max(1, int(size)))


class TreeStar:
    """树顶星光"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.phase = 0
        self.rays = 16

    def update(self):
        self.phase += 0.03

    def draw(self, surface, glow_surf):
        # 大范围发光
        glow_radius = int(60 + math.sin(self.phase * 2) * 15)
        for r in range(glow_radius, 0, -3):
            alpha = int(150 * (r / glow_radius) ** 0.5)
            pygame.draw.circle(glow_surf, (255, 255, 200, alpha), (int(self.x), int(self.y)), r)

        # 光芒
        for i in range(self.rays):
            angle = (i / self.rays) * math.pi * 2 + self.phase
            length = 50 + math.sin(self.phase * 3 + i) * 25
            end_x = self.x + math.cos(angle) * length
            end_y = self.y + math.sin(angle) * length

            pygame.draw.line(glow_surf, (255, 255, 200, 120),
                           (int(self.x), int(self.y)), (int(end_x), int(end_y)), 2)
            pygame.draw.line(surface, (255, 255, 220),
                           (int(self.x), int(self.y)), (int(end_x), int(end_y)), 1)

        # 中心
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 10)
        pygame.draw.circle(surface, (255, 255, 200), (int(self.x), int(self.y)), 6)


class GroundLights:
    """地面彩灯"""
    def __init__(self, cx, y):
        self.lights = []
        colors = [
            (255, 50, 50), (50, 255, 50), (50, 100, 255),
            (255, 255, 50), (255, 50, 255), (50, 255, 255),
            (255, 150, 50), (150, 255, 150),
        ]
        for i in range(35):
            self.lights.append({
                'x': cx + random.uniform(-200, 200),
                'y': y + random.uniform(-15, 25),
                'color': random.choice(colors),
                'phase': random.uniform(0, math.pi * 2),
                'speed': random.uniform(0.04, 0.1),
                'size': random.uniform(3, 7),
            })

    def update(self):
        for light in self.lights:
            light['phase'] += light['speed']

    def draw(self, surface, glow_surf):
        for light in self.lights:
            brightness = (math.sin(light['phase']) + 1) / 2
            size = light['size'] * (0.4 + brightness * 0.6)
            color = tuple(int(c * (0.3 + brightness * 0.7)) for c in light['color'])

            glow_color = (*color, int(100 * brightness))
            pygame.draw.circle(glow_surf, glow_color, (int(light['x']), int(light['y'])), int(size * 4))
            pygame.draw.circle(surface, color, (int(light['x']), int(light['y'])), int(size))


def draw_tree_outline_glow(surface, cx, base_y, height, frame):
    """绘制树轮廓的发光线条"""
    points = []
    for i in range(50):
        t = i / 49
        r = 145 * (1 - t) ** 0.7
        y = base_y - t * height

        # 左右轮廓点
        brightness = (math.sin(frame * 0.03 + t * 10) + 1) / 2
        if brightness > 0.3:
            alpha = int(80 * brightness)
            color = (255, 200, 50, alpha)

            # 左边
            pygame.draw.circle(surface, color, (int(cx - r), int(y)), 3)
            # 右边
            pygame.draw.circle(surface, color, (int(cx + r), int(y)), 3)


def main():
    cx = WIDTH // 2
    base_y = HEIGHT - 150
    tree_height = 420

    # 创建流动粒子
    flowing_particles = [FlowingParticle(tree_height) for _ in range(150)]

    # 创建固定发光粒子
    glow_particles = [GlowParticle(cx, base_y, tree_height) for _ in range(250)]

    # 拖尾粒子
    trail_particles = []

    # 星星
    star = TreeStar(cx, base_y - tree_height - 20)

    # 地面灯
    ground = GroundLights(cx, base_y + 30)

    # 烟花
    fireworks = []

    # 字体
    try:
        font_en = pygame.font.Font(None, 52)
        font_cn = pygame.font.SysFont('simsun', 30)
    except:
        font_en = pygame.font.Font(None, 52)
        font_cn = pygame.font.Font(None, 30)

    frame = 0
    running = True

    print("=" * 50)
    print("🎄 赛博圣诞树已启动！")
    print("🖱️  点击屏幕放烟花")
    print("🔄 按 R 重置粒子")
    print("⎋  按 ESC 退出")
    print("=" * 50)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    flowing_particles = [FlowingParticle(tree_height) for _ in range(150)]
            elif event.type == pygame.MOUSEBUTTONDOWN:
                fireworks.append(Firework(event.pos[0], event.pos[1]))

        # 清屏 - 深蓝黑色背景
        screen.fill((8, 8, 20))
        glow_layer.fill((0, 0, 0, 0))

        # 更新
        for p in flowing_particles:
            p.update()
        for p in glow_particles:
            p.update()
        star.update()
        ground.update()

        # 生成拖尾
        for p in flowing_particles:
            if random.random() < 0.15:
                x, y = p.get_pos(cx, base_y)
                trail_particles.append(TrailParticle(x, y, p.get_color()))

        # 更新拖尾
        trail_particles = [t for t in trail_particles if t.update()]
        # 限制数量
        if len(trail_particles) > 500:
            trail_particles = trail_particles[-500:]

        # 随机烟花
        if random.random() < 0.012:
            fx = random.choice([80, 150, 750, 820]) + random.randint(-30, 30)
            fy = random.randint(60, 180)
            fireworks.append(Firework(fx, fy))

        # 更新烟花
        fireworks = [f for f in fireworks if f.update()]

        # 绘制树轮廓发光
        draw_tree_outline_glow(glow_layer, cx, base_y, tree_height, frame)

        # 绘制固定发光粒子
        for p in glow_particles:
            p.draw(screen, glow_layer)

        # 绘制流动粒子
        for p in flowing_particles:
            x, y = p.get_pos(cx, base_y)
            color = p.get_color()
            size = p.size

            # 发光
            glow_color = (*color, 80)
            pygame.draw.circle(glow_layer, glow_color, (int(x), int(y)), int(size * 4))
            pygame.draw.circle(screen, color, (int(x), int(y)), int(size))

        # 绘制拖尾
        for t in trail_particles:
            t.draw(screen)

        # 绘制烟花
        for f in fireworks:
            f.draw(screen, glow_layer)

        # 绘制星星
        star.draw(screen, glow_layer)

        # 绘制地面灯
        ground.draw(screen, glow_layer)

        # 叠加发光层
        screen.blit(glow_layer, (0, 0), special_flags=pygame.BLEND_ADD)

        # 文字
        wobble = math.sin(frame * 0.04) * 2
        text_en = font_en.render("Merry Christmas", True, (255, 220, 100))
        text_rect = text_en.get_rect(center=(WIDTH // 2, HEIGHT - 80 + wobble))
        screen.blit(text_en, text_rect)

        try:
            text_cn = font_cn.render("圣诞快乐", True, (255, 255, 255))
            rect_cn = text_cn.get_rect(center=(WIDTH // 2, HEIGHT - 40))
            screen.blit(text_cn, rect_cn)
        except:
            pass

        pygame.display.flip()
        clock.tick(60)
        frame += 1

    pygame.quit()
    print("\n🎄 Merry Christmas! 圣诞快乐！🎄")


if __name__ == "__main__":
    main()
