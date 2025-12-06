"""
Advanced Christmas Tree Generator with Cyberpunk Style
高级圣诞树生成器 - 赛博朋克风格动态粒子效果
"""

import turtle
import random
import math
import time
from collections import deque

# 设置画布
screen = turtle.Screen()
screen.setup(900, 700)
screen.bgcolor("black")
screen.title("🎄 Merry Christmas - 圣诞快乐 🎄")
screen.tracer(0)

# 颜色配置
COLORS = {
    "gold": "#FFD700",
    "warm_white": "#FFFACD",
    "red": "#FF4444",
    "green": "#228B22",
    "blue": "#4169E1",
    "purple": "#9932CC",
    "cyan": "#00CED1",
    "orange": "#FFA500",
    "pink": "#FF69B4",
    "silver": "#C0C0C0",
}


class Particle:
    """粒子类 - 用于烟花和装饰效果"""

    def __init__(self, x, y, vx=0, vy=0, color="white", size=3, life=60, gravity=-0.05):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity
        self.fade = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.99  # 空气阻力
        self.life -= 1
        return self.life > 0

    def draw(self, pen):
        if self.life <= 0:
            return
        alpha = self.life / self.max_life if self.fade else 1
        current_size = max(1, self.size * alpha)
        pen.penup()
        pen.goto(self.x, self.y)
        pen.dot(current_size, self.color)


class Firework:
    """烟花类"""

    def __init__(self, x, y):
        self.particles = []
        self.x = x
        self.y = y

        # 选择烟花颜色主题
        color_themes = [
            [COLORS["gold"], COLORS["warm_white"], COLORS["orange"]],
            [COLORS["red"], COLORS["pink"], COLORS["orange"]],
            [COLORS["cyan"], COLORS["blue"], COLORS["purple"]],
            [COLORS["green"], COLORS["cyan"], COLORS["warm_white"]],
            [COLORS["purple"], COLORS["pink"], COLORS["blue"]],
        ]
        theme = random.choice(color_themes)

        # 创建爆炸粒子
        num_particles = random.randint(40, 60)
        for _ in range(num_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 8)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice(theme)
            size = random.uniform(2, 5)
            life = random.randint(40, 80)
            self.particles.append(Particle(x, y, vx, vy, color, size, life))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        return len(self.particles) > 0

    def draw(self, pen):
        for p in self.particles:
            p.draw(pen)


class SparkleParticle:
    """闪烁粒子 - 用于树上的装饰"""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.base_color = color
        self.phase = random.uniform(0, 2 * math.pi)
        self.speed = random.uniform(0.1, 0.2)
        self.base_size = random.uniform(3, 6)

    def update(self, frame):
        self.phase += self.speed
        return True

    def draw(self, pen, frame):
        brightness = (math.sin(self.phase) + 1) / 2
        size = self.base_size * (0.5 + brightness * 0.5)
        if brightness > 0.6:
            pen.penup()
            pen.goto(self.x, self.y)
            pen.dot(size + 2, "white")
        pen.penup()
        pen.goto(self.x, self.y)
        pen.dot(size, self.base_color)


class ChristmasTree:
    """圣诞树类"""

    def __init__(self):
        self.sparkles = []
        self.tree_particles = []
        self.init_sparkles()
        self.init_tree_particles()

    def get_tree_boundary(self, y):
        """获取给定y坐标处树的宽度"""
        # 树分三层
        if y < -120:
            # 最底层
            progress = (y + 180) / 60
            width = 180 - progress * 60
        elif y < -40:
            # 中间层
            progress = (y + 120) / 80
            width = 150 - progress * 50
        elif y < 60:
            # 顶层
            progress = (y + 40) / 100
            width = 120 - progress * 100
        else:
            width = 0
        return max(0, width / 2)

    def init_sparkles(self):
        """初始化树上的闪烁装饰"""
        colors = [
            COLORS["gold"],
            COLORS["red"],
            COLORS["blue"],
            COLORS["warm_white"],
            COLORS["cyan"],
            COLORS["pink"],
        ]
        for _ in range(60):
            y = random.randint(-170, 50)
            max_x = self.get_tree_boundary(y) - 10
            if max_x > 5:
                x = random.uniform(-max_x, max_x)
                color = random.choice(colors)
                self.sparkles.append(SparkleParticle(x, y, color))

    def init_tree_particles(self):
        """初始化树轮廓的粒子效果"""
        # 沿着树的轮廓添加粒子
        for i in range(200):
            y = random.uniform(-180, 60)
            max_x = self.get_tree_boundary(y)
            if random.random() < 0.5:
                x = max_x + random.uniform(-5, 5)
            else:
                x = -max_x + random.uniform(-5, 5)
            self.tree_particles.append(
                {"x": x, "y": y, "phase": random.uniform(0, 2 * math.pi)}
            )

    def draw_trunk(self, pen):
        """绘制树干"""
        pen.penup()
        pen.goto(-25, -230)
        pen.pendown()
        pen.color("#5D3A1A")
        pen.begin_fill()
        for _ in range(2):
            pen.forward(50)
            pen.left(90)
            pen.forward(50)
            pen.left(90)
        pen.end_fill()
        pen.penup()

    def draw_tree_body(self, pen):
        """绘制树身"""
        # 三层树冠
        layers = [
            {"base_y": -180, "height": 80, "base_width": 180},
            {"base_y": -120, "height": 100, "base_width": 150},
            {"base_y": -40, "height": 100, "base_width": 120},
        ]

        for layer in layers:
            pen.penup()
            pen.goto(-layer["base_width"] / 2, layer["base_y"])
            pen.pendown()
            pen.color("#0D5C0D")
            pen.begin_fill()
            pen.goto(0, layer["base_y"] + layer["height"])
            pen.goto(layer["base_width"] / 2, layer["base_y"])
            pen.goto(-layer["base_width"] / 2, layer["base_y"])
            pen.end_fill()
            pen.penup()

    def draw_tree_glow(self, pen, frame):
        """绘制树的边缘发光效果"""
        for p in self.tree_particles:
            brightness = (math.sin(frame * 0.05 + p["phase"]) + 1) / 2
            if brightness > 0.5:
                pen.penup()
                pen.goto(p["x"], p["y"])
                size = 2 + brightness * 2
                pen.dot(size, COLORS["gold"])

    def draw_star(self, pen, frame):
        """绘制树顶星星"""
        x, y = 0, 75
        # 外发光
        glow_size = 25 + math.sin(frame * 0.1) * 5
        pen.penup()
        pen.goto(x, y)
        pen.dot(glow_size, "#FFFF88")
        pen.dot(glow_size * 0.7, COLORS["gold"])

        # 星芒
        pen.color(COLORS["warm_white"])
        for i in range(8):
            angle = i * 45 + frame * 1.5
            length = 30 + math.sin(frame * 0.15 + i) * 10
            rad = math.radians(angle)
            pen.penup()
            pen.goto(x, y)
            pen.pendown()
            pen.pensize(2)
            end_x = x + math.cos(rad) * length
            end_y = y + math.sin(rad) * length
            pen.goto(end_x, end_y)
        pen.pensize(1)

        # 中心亮点
        pen.penup()
        pen.goto(x, y)
        pen.dot(10, "white")

    def draw_sparkles(self, pen, frame):
        """绘制闪烁装饰"""
        for sparkle in self.sparkles:
            sparkle.update(frame)
            sparkle.draw(pen, frame)

    def draw(self, pen, effect_pen, frame):
        """绘制完整的树"""
        self.draw_trunk(pen)
        self.draw_tree_body(pen)
        self.draw_tree_glow(effect_pen, frame)
        self.draw_star(effect_pen, frame)
        self.draw_sparkles(effect_pen, frame)


class SnowSystem:
    """雪花系统"""

    def __init__(self, num_flakes=80):
        self.flakes = []
        for _ in range(num_flakes):
            self.flakes.append(self.create_flake())

    def create_flake(self, y=None):
        return {
            "x": random.uniform(-450, 450),
            "y": y if y else random.uniform(-350, 350),
            "size": random.uniform(1, 4),
            "speed": random.uniform(1, 3),
            "drift": random.uniform(-0.5, 0.5),
        }

    def update(self):
        for flake in self.flakes:
            flake["y"] -= flake["speed"]
            flake["x"] += flake["drift"] + math.sin(flake["y"] * 0.02) * 0.5
            if flake["y"] < -350:
                flake["y"] = 350
                flake["x"] = random.uniform(-450, 450)

    def draw(self, pen):
        pen.color("white")
        for flake in self.flakes:
            pen.penup()
            pen.goto(flake["x"], flake["y"])
            pen.dot(flake["size"], "white")


def draw_ground_glow(pen, frame):
    """绘制地面反光效果"""
    for i in range(20):
        x = -200 + i * 20 + math.sin(frame * 0.05 + i) * 5
        y = -230 + math.sin(frame * 0.1 + i * 0.5) * 3
        brightness = (math.sin(frame * 0.08 + i * 0.3) + 1) / 2
        if brightness > 0.4:
            pen.penup()
            pen.goto(x, y)
            size = 3 + brightness * 3
            pen.dot(size, COLORS["gold"])


def draw_text(pen, frame):
    """绘制文字"""
    pen.penup()

    # 主标题
    y_offset = math.sin(frame * 0.05) * 3
    pen.goto(0, -270 + y_offset)

    # 颜色渐变
    colors = [COLORS["gold"], COLORS["warm_white"], COLORS["red"], COLORS["gold"]]
    idx = int(frame / 20) % len(colors)
    pen.color(colors[idx])

    pen.write("Merry Christmas", align="center", font=("Georgia", 28, "bold italic"))

    # 中文副标题
    pen.goto(0, -305)
    pen.color(COLORS["warm_white"])
    pen.write("圣诞快乐", align="center", font=("SimHei", 20, "normal"))


def main():
    """主函数"""
    # 创建画笔
    tree_pen = turtle.Turtle()
    tree_pen.hideturtle()
    tree_pen.speed(0)

    effect_pen = turtle.Turtle()
    effect_pen.hideturtle()
    effect_pen.speed(0)

    snow_pen = turtle.Turtle()
    snow_pen.hideturtle()
    snow_pen.speed(0)

    firework_pen = turtle.Turtle()
    firework_pen.hideturtle()
    firework_pen.speed(0)

    text_pen = turtle.Turtle()
    text_pen.hideturtle()
    text_pen.speed(0)

    # 初始化对象
    tree = ChristmasTree()
    snow = SnowSystem()
    fireworks = []

    frame = 0
    last_firework_time = 0

    # 绘制静态树（只画一次）
    tree.draw_trunk(tree_pen)
    tree.draw_tree_body(tree_pen)

    print("=" * 50)
    print("🎄 圣诞树动画已启动！")
    print("🎆 烟花会随机绽放")
    print("❄️  雪花飘落中...")
    print("=" * 50)
    print("按 Ctrl+C 或关闭窗口退出")

    try:
        while True:
            # 清除动态效果
            effect_pen.clear()
            snow_pen.clear()
            firework_pen.clear()
            text_pen.clear()

            # 更新和绘制雪花
            snow.update()
            snow.draw(snow_pen)

            # 绘制树的动态效果
            tree.draw_tree_glow(effect_pen, frame)
            tree.draw_star(effect_pen, frame)
            tree.draw_sparkles(effect_pen, frame)

            # 绘制地面反光
            draw_ground_glow(effect_pen, frame)

            # 绘制文字
            draw_text(text_pen, frame)

            # 烟花生成（间隔控制）
            if frame - last_firework_time > 60 and random.random() < 0.05:
                fx = random.choice([-300, -200, 200, 300]) + random.randint(-50, 50)
                fy = random.randint(150, 280)
                fireworks.append(Firework(fx, fy))
                last_firework_time = frame

            # 更新和绘制烟花
            fireworks = [f for f in fireworks if f.update()]
            for fw in fireworks:
                fw.draw(firework_pen)

            screen.update()
            frame += 1
            time.sleep(0.033)  # ~30 FPS

    except turtle.Terminator:
        pass
    except KeyboardInterrupt:
        print("\n🎄 动画已停止，祝你圣诞快乐！Merry Christmas! 🎄")


if __name__ == "__main__":
    main()
    try:
        screen.mainloop()
    except:
        pass
