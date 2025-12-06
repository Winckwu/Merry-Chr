"""
Christmas Tree Generator with Dynamic Effects
使用 Python Turtle 绘制带有动态粒子效果的圣诞树
"""

import turtle
import random
import math
import time

# 设置画布
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("black")
screen.title("Merry Christmas - 圣诞快乐")
screen.tracer(0)  # 关闭自动刷新以提高性能

# 创建画笔
def create_turtle(color="white", size=1):
    t = turtle.Turtle()
    t.hideturtle()
    t.penup()
    t.speed(0)
    t.color(color)
    t.pensize(size)
    return t

# 主画笔
pen = create_turtle()

# 粒子类
class Particle:
    def __init__(self, x, y, color, vx=0, vy=0, life=50, size=2):
        self.x = x
        self.y = y
        self.color = color
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.gravity = -0.1

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life -= 1
        return self.life > 0

    def draw(self, t):
        alpha = self.life / self.max_life
        t.goto(self.x, self.y)
        t.dot(self.size * alpha + 1, self.color)

# 烟花类
class Firework:
    def __init__(self, x, y):
        self.particles = []
        self.x = x
        self.y = y
        colors = ["red", "yellow", "orange", "white", "gold", "pink", "cyan", "magenta"]
        color = random.choice(colors)

        # 创建爆炸粒子
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, color, vx, vy, random.randint(30, 60), random.randint(2, 4)))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        return len(self.particles) > 0

    def draw(self, t):
        for p in self.particles:
            p.draw(t)

# 绘制圣诞树
def draw_tree(t):
    # 树干
    t.penup()
    t.goto(-20, -200)
    t.pendown()
    t.color("#8B4513")
    t.begin_fill()
    for _ in range(2):
        t.forward(40)
        t.left(90)
        t.forward(50)
        t.left(90)
    t.end_fill()
    t.penup()

    # 树身（三层三角形）
    layers = [
        {"y": -150, "width": 160, "height": 100},
        {"y": -80, "width": 130, "height": 90},
        {"y": -10, "width": 100, "height": 80},
    ]

    for layer in layers:
        t.goto(-layer["width"] // 2, layer["y"])
        t.pendown()
        t.color("dark green")
        t.begin_fill()
        t.goto(0, layer["y"] + layer["height"])
        t.goto(layer["width"] // 2, layer["y"])
        t.goto(-layer["width"] // 2, layer["y"])
        t.end_fill()
        t.penup()

    # 树顶星星
    draw_star(t, 0, 85, 15, "gold")

# 绘制星星
def draw_star(t, x, y, size, color):
    t.penup()
    t.goto(x, y)
    t.color(color)
    t.begin_fill()
    t.pendown()
    for _ in range(5):
        t.forward(size)
        t.right(144)
    t.end_fill()
    t.penup()

# 获取树的装饰品位置
def get_decoration_positions():
    positions = []
    # 基于树的形状生成装饰位置
    layers = [
        {"y_start": -150, "y_end": -50, "width_start": 160, "width_end": 40},
        {"y_start": -80, "y_end": 10, "width_start": 130, "width_end": 30},
        {"y_start": -10, "y_end": 70, "width_start": 100, "width_end": 20},
    ]

    for layer in layers:
        for _ in range(8):
            y = random.randint(layer["y_start"], layer["y_end"])
            progress = (y - layer["y_start"]) / (layer["y_end"] - layer["y_start"])
            width = layer["width_start"] - progress * (layer["width_start"] - layer["width_end"])
            x = random.randint(int(-width // 2 + 10), int(width // 2 - 10))
            positions.append((x, y))

    return positions

# 绘制装饰品
def draw_decorations(t, positions):
    colors = ["red", "gold", "blue", "silver", "purple", "orange", "pink"]
    for x, y in positions:
        t.penup()
        t.goto(x, y)
        color = random.choice(colors)
        size = random.randint(4, 8)
        t.dot(size, color)

# 绘制闪烁的灯光
def draw_lights(t, positions, frame):
    for i, (x, y) in enumerate(positions):
        if (i + frame) % 3 == 0:
            t.penup()
            t.goto(x, y)
            brightness = abs(math.sin(frame * 0.1 + i)) * 0.5 + 0.5
            size = int(6 * brightness + 2)
            colors = ["yellow", "white", "gold"]
            t.dot(size, random.choice(colors))

# 绘制雪花
snow_particles = []
def init_snow():
    global snow_particles
    for _ in range(50):
        x = random.randint(-400, 400)
        y = random.randint(-300, 300)
        size = random.uniform(1, 3)
        speed = random.uniform(1, 3)
        snow_particles.append([x, y, size, speed])

def update_snow():
    for snow in snow_particles:
        snow[1] -= snow[3]  # 下落
        snow[0] += random.uniform(-0.5, 0.5)  # 左右飘动
        if snow[1] < -300:
            snow[1] = 300
            snow[0] = random.randint(-400, 400)

def draw_snow(t):
    t.color("white")
    for snow in snow_particles:
        t.penup()
        t.goto(snow[0], snow[1])
        t.dot(snow[2], "white")

# 绘制 "Merry Christmas" 文字
def draw_text(t, frame):
    t.penup()
    t.goto(0, -250)

    # 文字颜色渐变效果
    colors = ["gold", "yellow", "orange", "red"]
    color_idx = int(frame / 10) % len(colors)
    t.color(colors[color_idx])

    t.write("Merry Christmas", align="center", font=("Arial", 24, "bold"))

    t.goto(0, -280)
    t.color("white")
    t.write("圣诞快乐", align="center", font=("SimHei", 18, "normal"))

# 绘制光芒效果
def draw_glow(t, x, y, size, color, frame):
    glow_size = size + math.sin(frame * 0.2) * 3
    t.penup()
    t.goto(x, y)
    for i in range(3):
        t.dot(glow_size - i * 2, color)

# 绘制树顶光芒
def draw_top_glow(t, frame):
    x, y = 0, 85
    # 放射状光芒
    t.color("gold")
    for i in range(8):
        angle = i * 45 + frame * 2
        length = 20 + math.sin(frame * 0.1 + i) * 10
        rad = math.radians(angle)
        end_x = x + math.cos(rad) * length
        end_y = y + math.sin(rad) * length
        t.penup()
        t.goto(x, y)
        t.pendown()
        t.goto(end_x, end_y)
        t.penup()

    # 中心光点
    t.goto(x, y)
    glow_size = 8 + math.sin(frame * 0.3) * 3
    t.dot(glow_size, "white")

# 主动画循环
def main():
    tree_pen = create_turtle()
    effect_pen = create_turtle()
    snow_pen = create_turtle()
    text_pen = create_turtle()
    firework_pen = create_turtle()

    # 初始化
    init_snow()
    decoration_positions = get_decoration_positions()
    light_positions = get_decoration_positions()

    fireworks = []
    frame = 0

    # 绘制静态树
    draw_tree(tree_pen)
    draw_decorations(tree_pen, decoration_positions)

    print("圣诞树动画已启动！按 Ctrl+C 或关闭窗口退出。")
    print("烟花会随机出现，享受节日氛围吧！")

    try:
        while True:
            # 清除动态元素
            effect_pen.clear()
            snow_pen.clear()
            text_pen.clear()
            firework_pen.clear()

            # 更新和绘制雪花
            update_snow()
            draw_snow(snow_pen)

            # 绘制闪烁灯光
            draw_lights(effect_pen, light_positions, frame)

            # 绘制树顶光芒
            draw_top_glow(effect_pen, frame)

            # 绘制文字
            draw_text(text_pen, frame)

            # 随机创建烟花
            if random.random() < 0.03:  # 3% 概率每帧创建烟花
                fx = random.randint(-350, 350)
                fy = random.randint(100, 250)
                fireworks.append(Firework(fx, fy))

            # 更新和绘制烟花
            fireworks = [f for f in fireworks if f.update()]
            for fw in fireworks:
                fw.draw(firework_pen)

            screen.update()
            frame += 1
            time.sleep(0.03)  # 约30帧/秒

    except turtle.Terminator:
        pass
    except KeyboardInterrupt:
        print("\n动画已停止，祝你圣诞快乐！")

if __name__ == "__main__":
    main()
    screen.mainloop()
