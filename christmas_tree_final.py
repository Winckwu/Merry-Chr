"""
圣诞树 - 最终版
高度还原截图效果的螺旋发光圣诞树
"""

import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 900, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Merry Christmas - 圣诞快乐")
clock = pygame.time.Clock()


def draw_glow_line(surface, start, end, color, width, glow_width=20):
    """绘制发光线条"""
    # 发光层
    for i in range(glow_width, 0, -2):
        alpha = int(50 * (i / glow_width) ** 0.5)
        glow_color = (*color[:3], alpha)
        pygame.draw.line(surface, glow_color, start, end, width + i)

    # 主线
    pygame.draw.line(surface, color, start, end, width)


def generate_spiral_points(cx, cy, base_radius=150, height=420, turns=6):
    """生成螺旋点"""
    points = []
    steps = 500

    for i in range(steps):
        progress = i / steps
        angle = progress * turns * 2 * math.pi

        # 半径从大到小
        radius = base_radius * (1 - progress * 0.95)

        x = cx + math.cos(angle) * radius
        y = cy + height / 2 - progress * height

        points.append((x, y, progress))

    return points


def draw_spiral_tree(surface, cx, cy):
    """绘制螺旋圣诞树"""
    points = generate_spiral_points(cx, cy, base_radius=150, height=430, turns=6)

    # 创建发光surface
    glow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    # 绘制螺旋线
    for i in range(len(points) - 1):
        x1, y1, p1 = points[i]
        x2, y2, p2 = points[i + 1]

        # 颜色渐变 - 底部暖色，顶部更亮
        brightness = 0.6 + p1 * 0.4
        r = int(255 * brightness)
        g = int(200 * brightness)
        b = int(50 * brightness)

        # 线宽从粗到细
        width = int(4 * (1 - p1 * 0.6)) + 1

        # 发光效果
        glow_radius = int(15 * (1 - p1 * 0.5))
        for gr in range(glow_radius, 0, -2):
            alpha = int(40 * (gr / glow_radius))
            glow_color = (r, g, b // 2, alpha)
            pygame.draw.line(glow_surf, glow_color, (x1, y1), (x2, y2), width + gr)

        # 主线
        pygame.draw.line(surface, (r, g, b), (x1, y1), (x2, y2), width)

    surface.blit(glow_surf, (0, 0), special_flags=pygame.BLEND_ADD)
    return points


def draw_decorations(surface, points):
    """绘制装饰球"""
    deco_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    colors = [
        (255, 60, 60),    # 红
        (60, 255, 60),    # 绿
        (60, 120, 255),   # 蓝
        (255, 255, 60),   # 黄
        (255, 60, 255),   # 粉
        (60, 255, 255),   # 青
        (255, 150, 60),   # 橙
        (255, 255, 255),  # 白
    ]

    decorations = []

    # 每隔一定距离放置装饰
    for i, (x, y, progress) in enumerate(points):
        if i % 12 == 0 and progress < 0.95:
            color = random.choice(colors)
            size = random.randint(5, 9)
            decorations.append((x, y, color, size))

    for x, y, color, size in decorations:
        # 发光
        for r in range(size + 8, 0, -2):
            alpha = int(100 * (r / (size + 8)) ** 0.5)
            pygame.draw.circle(deco_surf, (*color, alpha), (int(x), int(y)), r)

        # 球体
        pygame.draw.circle(surface, color, (int(x), int(y)), size)
        # 高光
        pygame.draw.circle(surface, (255, 255, 255), (int(x) - 2, int(y) - 2), size // 3)

    surface.blit(deco_surf, (0, 0), special_flags=pygame.BLEND_ADD)
    return decorations


def draw_star(surface, cx, cy):
    """绘制树顶星星"""
    star_y = cy - 230
    glow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    # 大范围光晕
    for r in range(120, 0, -3):
        alpha = int(180 * (r / 120) ** 0.3)
        color = (255, 255, 200, alpha)
        pygame.draw.circle(glow_surf, color, (cx, star_y), r)

    # 光芒射线
    num_rays = 16
    for i in range(num_rays):
        angle = i * (360 / num_rays)
        length = 80 if i % 2 == 0 else 50

        rad = math.radians(angle)
        end_x = cx + math.cos(rad) * length
        end_y = star_y + math.sin(rad) * length

        # 发光射线
        for w in range(8, 0, -2):
            alpha = int(150 * (w / 8))
            pygame.draw.line(glow_surf, (255, 255, 220, alpha),
                           (cx, star_y), (end_x, end_y), w)

        pygame.draw.line(surface, (255, 255, 240), (cx, star_y), (end_x, end_y), 2)

    surface.blit(glow_surf, (0, 0), special_flags=pygame.BLEND_ADD)

    # 中心亮点
    pygame.draw.circle(surface, (255, 255, 255), (cx, star_y), 15)
    pygame.draw.circle(surface, (255, 255, 240), (cx, star_y), 10)


def draw_sparkles(surface, points, frame):
    """绘制闪烁的光点"""
    sparkle_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    for i, (x, y, progress) in enumerate(points):
        if i % 5 == 0:
            # 闪烁效果
            brightness = (math.sin(frame * 0.1 + i * 0.5) + 1) / 2
            if brightness > 0.6:
                size = int(3 * brightness)
                alpha = int(200 * brightness)
                colors = [(255, 255, 200), (255, 220, 100), (255, 200, 150)]
                color = random.choice(colors)

                pygame.draw.circle(sparkle_surf, (*color, alpha), (int(x), int(y)), size + 3)
                pygame.draw.circle(surface, color, (int(x), int(y)), size)

    surface.blit(sparkle_surf, (0, 0), special_flags=pygame.BLEND_ADD)


def draw_text(surface, cx, cy):
    """绘制文字"""
    # 英文
    try:
        font_en = pygame.font.SysFont('georgia', 48, italic=True)
    except:
        font_en = pygame.font.Font(None, 48)

    text_en = font_en.render("Merry Christmas", True, (200, 170, 80))
    rect_en = text_en.get_rect(center=(cx, cy + 260))
    surface.blit(text_en, rect_en)

    # 中文
    try:
        font_cn = pygame.font.SysFont('simsun', 28)
        text_cn = font_cn.render("圣诞快乐", True, (220, 190, 100))
        rect_cn = text_cn.get_rect(center=(cx, cy + 305))
        surface.blit(text_cn, rect_cn)
    except:
        pass


def main():
    cx, cy = WIDTH // 2, HEIGHT // 2 + 30

    print("=" * 50)
    print("🎄 圣诞树已启动！")
    print("⎋  按 ESC 退出")
    print("=" * 50)

    # 预先生成螺旋点
    points = generate_spiral_points(cx, cy, base_radius=150, height=430, turns=6)

    frame = 0
    running = True

    # 静态元素surface
    static_surface = pygame.Surface((WIDTH, HEIGHT))
    static_surface.fill((10, 22, 40))

    # 绘制静态元素
    draw_spiral_tree(static_surface, cx, cy)
    decorations = draw_decorations(static_surface, points)
    draw_star(static_surface, cx, cy)
    draw_text(static_surface, cx, cy)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # 复制静态背景
        screen.blit(static_surface, (0, 0))

        # 绘制动态闪烁
        draw_sparkles(screen, points, frame)

        pygame.display.flip()
        clock.tick(30)
        frame += 1

    pygame.quit()
    print("\n🎄 Merry Christmas! 圣诞快乐！🎄")


if __name__ == "__main__":
    main()
