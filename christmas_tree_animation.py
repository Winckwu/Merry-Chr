"""
圣诞树动画 - 螺旋线条逐渐绘制版
可以看到线条一圈圈绕上去的过程
"""

import pygame
import math
import random
import time

pygame.init()

WIDTH, HEIGHT = 900, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎄 Merry Christmas - 圣诞快乐")
clock = pygame.time.Clock()


class ChristmasTreeAnimation:
    def __init__(self, cx, cy):
        self.cx = cx
        self.cy = cy
        self.base_radius = 150
        self.height = 430
        self.turns = 6

        # 动画状态
        self.progress = 0  # 0 到 1
        self.speed = 0.003  # 绘制速度
        self.drawing_done = False

        # 存储已绘制的点
        self.drawn_points = []
        self.decorations = []

        # 发光层
        self.glow_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.tree_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def get_point_at(self, t):
        """获取进度 t 处的点坐标"""
        angle = t * self.turns * 2 * math.pi
        radius = self.base_radius * (1 - t * 0.95)

        x = self.cx + math.cos(angle) * radius
        y = self.cy + self.height / 2 - t * self.height

        return x, y, t

    def update(self):
        """更新动画"""
        if self.progress < 1:
            # 添加新的点
            steps_per_frame = 3
            for _ in range(steps_per_frame):
                if self.progress < 1:
                    point = self.get_point_at(self.progress)
                    self.drawn_points.append(point)

                    # 随机添加装饰
                    if random.random() < 0.02 and self.progress < 0.95:
                        colors = [
                            (255, 60, 60), (60, 255, 60), (60, 120, 255),
                            (255, 255, 60), (255, 60, 255), (60, 255, 255),
                            (255, 150, 60), (255, 255, 255),
                        ]
                        self.decorations.append({
                            'x': point[0],
                            'y': point[1],
                            'color': random.choice(colors),
                            'size': random.randint(5, 9),
                        })

                    self.progress += self.speed

            if self.progress >= 1:
                self.drawing_done = True

    def draw_spiral(self, surface):
        """绘制已完成的螺旋部分"""
        if len(self.drawn_points) < 2:
            return

        # 清空surface
        self.glow_surface.fill((0, 0, 0, 0))
        self.tree_surface.fill((0, 0, 0, 0))

        # 绘制螺旋线
        for i in range(len(self.drawn_points) - 1):
            x1, y1, p1 = self.drawn_points[i]
            x2, y2, p2 = self.drawn_points[i + 1]

            # 颜色 - 金色渐变
            brightness = 0.6 + p1 * 0.4
            r = int(255 * brightness)
            g = int(200 * brightness)
            b = int(50 * brightness)

            # 线宽
            width = int(4 * (1 - p1 * 0.6)) + 1

            # 发光效果
            glow_radius = int(12 * (1 - p1 * 0.4))
            for gr in range(glow_radius, 0, -3):
                alpha = int(35 * (gr / glow_radius))
                pygame.draw.line(self.glow_surface, (r, g, b // 2, alpha),
                               (x1, y1), (x2, y2), width + gr)

            # 主线
            pygame.draw.line(self.tree_surface, (r, g, b), (x1, y1), (x2, y2), width)

        # 绘制当前绘制点的亮光（画笔头）
        if self.drawn_points and not self.drawing_done:
            x, y, _ = self.drawn_points[-1]
            for r in range(20, 0, -3):
                alpha = int(150 * (r / 20))
                pygame.draw.circle(self.glow_surface, (255, 255, 200, alpha), (int(x), int(y)), r)
            pygame.draw.circle(self.tree_surface, (255, 255, 255), (int(x), int(y)), 4)

        surface.blit(self.glow_surface, (0, 0), special_flags=pygame.BLEND_ADD)
        surface.blit(self.tree_surface, (0, 0))

    def draw_decorations(self, surface):
        """绘制装饰球"""
        deco_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        for deco in self.decorations:
            x, y = deco['x'], deco['y']
            color = deco['color']
            size = deco['size']

            # 发光
            for r in range(size + 6, 0, -2):
                alpha = int(80 * (r / (size + 6)) ** 0.5)
                pygame.draw.circle(deco_surf, (*color, alpha), (int(x), int(y)), r)

            pygame.draw.circle(surface, color, (int(x), int(y)), size)
            pygame.draw.circle(surface, (255, 255, 255), (int(x) - 2, int(y) - 2), size // 3)

        surface.blit(deco_surf, (0, 0), special_flags=pygame.BLEND_ADD)

    def draw_star(self, surface, frame):
        """绘制树顶星星（只在绘制完成后显示）"""
        if not self.drawing_done:
            return

        star_y = self.cy - 230
        glow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        # 渐入效果
        fade_in = min(1, (self.progress - 1) * 10 + frame * 0.02)
        fade_in = min(1, max(0, fade_in))

        # 光晕
        for r in range(100, 0, -3):
            alpha = int(150 * fade_in * (r / 100) ** 0.3)
            pygame.draw.circle(glow_surf, (255, 255, 200, alpha), (self.cx, star_y), r)

        # 光芒
        pulse = math.sin(frame * 0.1) * 0.2 + 1
        for i in range(16):
            angle = i * 22.5 + frame * 0.5
            length = (70 if i % 2 == 0 else 40) * pulse

            rad = math.radians(angle)
            end_x = self.cx + math.cos(rad) * length
            end_y = star_y + math.sin(rad) * length

            for w in range(6, 0, -2):
                alpha = int(120 * fade_in * (w / 6))
                pygame.draw.line(glow_surf, (255, 255, 220, alpha),
                               (self.cx, star_y), (end_x, end_y), w)

        surface.blit(glow_surf, (0, 0), special_flags=pygame.BLEND_ADD)

        # 中心
        pygame.draw.circle(surface, (255, 255, 255), (self.cx, star_y), 12)
        pygame.draw.circle(surface, (255, 255, 240), (self.cx, star_y), 8)

    def draw_sparkles(self, surface, frame):
        """绘制闪烁"""
        if not self.drawing_done:
            return

        for i, (x, y, p) in enumerate(self.drawn_points[::8]):
            brightness = (math.sin(frame * 0.15 + i * 0.3) + 1) / 2
            if brightness > 0.7:
                size = int(2 + brightness * 2)
                pygame.draw.circle(surface, (255, 255, 200), (int(x), int(y)), size)


def draw_text(surface, cx, cy, show=True, frame=0):
    """绘制文字"""
    if not show:
        return

    # 渐入效果
    alpha = min(255, frame * 5)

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
    print("🎄 圣诞树动画开始绘制...")
    print("⎋  按 ESC 退出")
    print("🔄 按 R 重新绘制")
    print("=" * 50)

    tree = ChristmasTreeAnimation(cx, cy)
    frame = 0
    text_frame = 0
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    # 重新开始
                    tree = ChristmasTreeAnimation(cx, cy)
                    frame = 0
                    text_frame = 0

        # 清屏
        screen.fill((10, 22, 40))

        # 更新动画
        tree.update()

        # 绘制
        tree.draw_spiral(screen)
        tree.draw_decorations(screen)
        tree.draw_star(screen, frame)
        tree.draw_sparkles(screen, frame)

        # 文字（绘制完成后显示）
        if tree.drawing_done:
            text_frame += 1
            draw_text(screen, cx, cy, True, text_frame)

        pygame.display.flip()
        clock.tick(60)
        frame += 1

    pygame.quit()
    print("\n🎄 Merry Christmas! 圣诞快乐！🎄")


if __name__ == "__main__":
    main()
