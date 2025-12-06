"""
圣诞树粒子特效 - 仿赛博朋克风格
使用 pygame 实现发光粒子效果
"""

import pygame
import random
import math
import sys

# 初始化
pygame.init()

# 屏幕设置
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Merry Christmas - 圣诞快乐")
clock = pygame.time.Clock()

# 创建一个用于发光效果的surface
glow_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)


def create_glow_circle(radius, color):
    """创建发光圆形surface"""
    size = radius * 4
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    for i in range(radius, 0, -1):
        alpha = int(255 * (i / radius) ** 2 * 0.3)
        r, g, b = color[:3]
        pygame.draw.circle(surf, (r, g, b, alpha), (size // 2, size // 2), i * 2)
    return surf


class TreeParticle:
    """树身粒子"""
    def __init__(self, angle, height, radius):
        self.angle = angle
        self.height = height
        self.radius = radius
        self.speed = random.uniform(0.01, 0.03)
        self.brightness = random.uniform(0.5, 1.0)
        self.twinkle_speed = random.uniform(0.05, 0.15)
        self.twinkle_offset = random.uniform(0, math.pi * 2)
        self.color_type = random.choice(['gold', 'warm', 'white', 'red', 'green', 'blue'])
        self.size = random.uniform(2, 5)

    def update(self):
        self.angle += self.speed
        self.twinkle_offset += self.twinkle_speed

    def get_pos(self, cx, base_y):
        # 螺旋形状 - 从底部到顶部半径逐渐减小
        progress = self.height  # 0 = 底部, 1 = 顶部
        current_radius = self.radius * (1 - progress * 0.9)
        x = cx + math.cos(self.angle) * current_radius
        y = base_y - self.height * 350  # 树高度
        return x, y

    def get_color(self):
        twinkle = (math.sin(self.twinkle_offset) + 1) / 2
        brightness = self.brightness * (0.6 + twinkle * 0.4)

        colors = {
            'gold': (255, 215, 0),
            'warm': (255, 200, 100),
            'white': (255, 255, 240),
            'red': (255, 80, 80),
            'green': (100, 255, 100),
            'blue': (100, 150, 255),
        }
        base = colors[self.color_type]
        return tuple(int(c * brightness) for c in base)


class Firework:
    """烟花粒子"""
    def __init__(self, x, y):
        self.particles = []
        self.x = x
        self.y = y

        # 颜色主题
        themes = [
            [(255, 220, 100), (255, 180, 50), (255, 255, 200)],
            [(255, 100, 100), (255, 150, 100), (255, 200, 150)],
            [(100, 200, 255), (150, 220, 255), (200, 240, 255)],
            [(255, 100, 200), (255, 150, 220), (255, 200, 240)],
            [(100, 255, 150), (150, 255, 180), (200, 255, 220)],
        ]
        theme = random.choice(themes)

        # 创建爆炸粒子
        for _ in range(random.randint(50, 80)):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 8)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color': random.choice(theme),
                'life': random.randint(40, 70),
                'max_life': 70,
                'size': random.uniform(2, 4),
            })

    def update(self):
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.1  # 重力
            p['vx'] *= 0.98  # 阻力
            p['life'] -= 1

        self.particles = [p for p in self.particles if p['life'] > 0]
        return len(self.particles) > 0

    def draw(self, surface):
        for p in self.particles:
            alpha = p['life'] / p['max_life']
            size = p['size'] * alpha
            color = tuple(int(c * alpha) for c in p['color'])

            # 发光效果
            glow_size = int(size * 3)
            if glow_size > 1:
                glow_color = (*color, int(100 * alpha))
                pygame.draw.circle(surface, glow_color, (int(p['x']), int(p['y'])), glow_size)

            pygame.draw.circle(surface, color, (int(p['x']), int(p['y'])), max(1, int(size)))


class SparkleParticle:
    """飘散的火花粒子"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-3, -1)
        self.life = random.randint(30, 60)
        self.max_life = self.life
        self.color = random.choice([
            (255, 220, 100),
            (255, 200, 80),
            (255, 255, 200),
            (255, 180, 50),
        ])
        self.size = random.uniform(1, 3)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.02
        self.vx *= 0.99
        self.life -= 1
        return self.life > 0

    def draw(self, surface):
        alpha = self.life / self.max_life
        color = tuple(int(c * alpha) for c in self.color)
        size = self.size * alpha
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), max(1, int(size)))


class StarGlow:
    """树顶星星"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.phase = 0
        self.rays = []
        for i in range(12):
            self.rays.append({
                'angle': i * 30,
                'length': random.uniform(30, 60),
                'speed': random.uniform(0.5, 1.5),
            })

    def update(self):
        self.phase += 0.05
        for ray in self.rays:
            ray['angle'] += ray['speed']

    def draw(self, surface):
        # 外发光
        glow_size = int(40 + math.sin(self.phase) * 10)
        for i in range(glow_size, 0, -2):
            alpha = int(100 * (i / glow_size) ** 2)
            pygame.draw.circle(surface, (255, 255, 200, alpha),
                             (int(self.x), int(self.y)), i)

        # 光芒射线
        for ray in self.rays:
            length = ray['length'] + math.sin(self.phase + ray['angle'] * 0.1) * 15
            angle_rad = math.radians(ray['angle'])
            end_x = self.x + math.cos(angle_rad) * length
            end_y = self.y + math.sin(angle_rad) * length

            # 渐变线条
            for i in range(3):
                alpha = 150 - i * 40
                width = 3 - i
                color = (255, 255, 200, alpha)
                pygame.draw.line(surface, color,
                               (int(self.x), int(self.y)),
                               (int(end_x), int(end_y)), width)

        # 中心亮点
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 8)
        pygame.draw.circle(surface, (255, 255, 240), (int(self.x), int(self.y)), 5)


class GroundDecoration:
    """底部装饰光点"""
    def __init__(self):
        self.lights = []
        for i in range(30):
            self.lights.append({
                'x': WIDTH // 2 + random.uniform(-180, 180),
                'y': HEIGHT - 130 + random.uniform(-10, 20),
                'color': random.choice([
                    (255, 50, 50),    # 红
                    (50, 255, 50),    # 绿
                    (50, 50, 255),    # 蓝
                    (255, 255, 50),   # 黄
                    (255, 100, 255),  # 粉
                    (50, 255, 255),   # 青
                ]),
                'phase': random.uniform(0, math.pi * 2),
                'speed': random.uniform(0.05, 0.1),
                'size': random.uniform(3, 6),
            })

    def update(self):
        for light in self.lights:
            light['phase'] += light['speed']

    def draw(self, surface):
        for light in self.lights:
            brightness = (math.sin(light['phase']) + 1) / 2
            size = light['size'] * (0.5 + brightness * 0.5)
            color = tuple(int(c * (0.5 + brightness * 0.5)) for c in light['color'])

            # 发光效果
            glow_size = int(size * 3)
            glow_color = (*color, int(80 * brightness))
            pygame.draw.circle(surface, glow_color, (int(light['x']), int(light['y'])), glow_size)
            pygame.draw.circle(surface, color, (int(light['x']), int(light['y'])), int(size))


def main():
    # 创建树粒子 - 螺旋分布
    tree_particles = []
    num_spirals = 5  # 螺旋数量
    particles_per_spiral = 80

    for spiral in range(num_spirals):
        base_angle = spiral * (2 * math.pi / num_spirals)
        for i in range(particles_per_spiral):
            height = i / particles_per_spiral
            angle = base_angle + height * math.pi * 6  # 螺旋圈数
            radius = 120 - height * 60  # 底部宽，顶部窄
            tree_particles.append(TreeParticle(angle, height, radius))

    # 额外随机粒子填充树身
    for _ in range(200):
        height = random.uniform(0, 1)
        angle = random.uniform(0, math.pi * 2)
        max_radius = 130 * (1 - height * 0.85)
        radius = random.uniform(0, max_radius)
        tree_particles.append(TreeParticle(angle, height, radius))

    # 其他元素
    star = StarGlow(WIDTH // 2, 100)
    ground = GroundDecoration()
    fireworks = []
    sparkles = []

    # 字体
    try:
        font_large = pygame.font.Font(None, 48)
        font_small = pygame.font.SysFont('simsun', 28)
    except:
        font_large = pygame.font.Font(None, 48)
        font_small = pygame.font.Font(None, 28)

    frame = 0
    running = True

    print("=" * 50)
    print("🎄 圣诞树粒子特效已启动！")
    print("🎆 点击屏幕可以放烟花")
    print("按 ESC 或关闭窗口退出")
    print("=" * 50)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # 点击放烟花
                fireworks.append(Firework(event.pos[0], event.pos[1]))

        # 清屏
        screen.fill((5, 5, 15))
        glow_surface.fill((0, 0, 0, 0))

        # 更新
        for p in tree_particles:
            p.update()
        star.update()
        ground.update()

        # 随机生成烟花
        if random.random() < 0.015:
            fx = random.choice([100, 200, 700, 800]) + random.randint(-50, 50)
            fy = random.randint(80, 200)
            fireworks.append(Firework(fx, fy))

        # 更新烟花
        fireworks = [f for f in fireworks if f.update()]

        # 随机生成树周围的火花
        if random.random() < 0.3:
            sx = WIDTH // 2 + random.uniform(-100, 100)
            sy = random.uniform(150, 450)
            sparkles.append(SparkleParticle(sx, sy))

        # 更新火花
        sparkles = [s for s in sparkles if s.update()]

        # 绘制树粒子
        cx = WIDTH // 2
        base_y = HEIGHT - 120

        for p in tree_particles:
            x, y = p.get_pos(cx, base_y)
            color = p.get_color()
            size = p.size * (0.7 + (math.sin(p.twinkle_offset) + 1) / 2 * 0.3)

            # 发光效果
            glow_color = (*color, 60)
            pygame.draw.circle(glow_surface, glow_color, (int(x), int(y)), int(size * 3))
            pygame.draw.circle(screen, color, (int(x), int(y)), int(size))

        # 绘制火花
        for s in sparkles:
            s.draw(screen)

        # 绘制烟花
        for f in fireworks:
            f.draw(glow_surface)
            f.draw(screen)

        # 绘制星星
        star.draw(glow_surface)
        star.draw(screen)

        # 绘制底部装饰
        ground.draw(glow_surface)
        ground.draw(screen)

        # 叠加发光层
        screen.blit(glow_surface, (0, 0), special_flags=pygame.BLEND_ADD)

        # 绘制文字
        text_color = (255, 220, 100)
        glow_offset = int(math.sin(frame * 0.05) * 3)

        text1 = font_large.render("Merry Christmas", True, text_color)
        text1_rect = text1.get_rect(center=(WIDTH // 2, HEIGHT - 60 + glow_offset))
        screen.blit(text1, text1_rect)

        try:
            text2 = font_small.render("圣诞快乐", True, (255, 255, 255))
            text2_rect = text2.get_rect(center=(WIDTH // 2, HEIGHT - 25))
            screen.blit(text2, text2_rect)
        except:
            pass

        pygame.display.flip()
        clock.tick(60)
        frame += 1

    pygame.quit()
    print("\n🎄 圣诞快乐！Merry Christmas! 🎄")


if __name__ == "__main__":
    main()
