"""
圣诞树 - 螺旋线条版
使用 turtle 绘制金色螺旋线条圣诞树
"""

import turtle
import random
import math
import time

# 设置画布
screen = turtle.Screen()
screen.setup(900, 750)
screen.bgcolor("#0a1628")
screen.title("🎄 Merry Christmas")
screen.tracer(0)


def create_pen(color="white", size=1):
    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)
    t.color(color)
    t.pensize(size)
    t.penup()
    return t


def draw_spiral_tree(pen, cx, cy, show_animation=True):
    """绘制螺旋圣诞树"""
    decorations = []  # 存储装饰品位置

    # 绘制多层螺旋形成发光效果
    # 外层光晕（暗金色，粗线）
    colors_sizes = [
        ("#3d2a00", 8),   # 最外层暗光
        ("#5c4000", 6),   # 中层
        ("#8b6914", 4),   # 亮层
        ("#c9a227", 2.5), # 主线
        ("#ffd700", 1.5), # 核心亮线
    ]

    for color, size in colors_sizes:
        pen.penup()
        pen.goto(cx, cy - 250)
        pen.setheading(90)
        pen.color(color)
        pen.pensize(size)

        # 螺旋参数
        angle = 0
        radius = 140
        height = 0
        total_height = 400

        pen.pendown()

        while height < total_height:
            # 计算当前位置
            progress = height / total_height
            current_radius = radius * (1 - progress * 0.92)

            x = cx + math.cos(math.radians(angle)) * current_radius
            y = cy - 250 + height

            pen.goto(x, y)

            # 保存装饰位置（只在主线时保存）
            if color == "#c9a227" and random.random() < 0.08:
                decorations.append((x, y))

            angle += 8
            height += 1.2

            if show_animation and height % 20 == 0:
                screen.update()

        pen.penup()

    return decorations


def draw_decorations(pen, decorations):
    """绘制彩色装饰球"""
    colors = [
        "#ff4444",  # 红
        "#44ff44",  # 绿
        "#4488ff",  # 蓝
        "#ffff44",  # 黄
        "#ff44ff",  # 粉
        "#44ffff",  # 青
        "#ff8844",  # 橙
        "#ffffff",  # 白
    ]

    for x, y in decorations:
        color = random.choice(colors)
        size = random.randint(4, 8)

        # 发光效果
        pen.goto(x, y)
        pen.dot(size + 4, "#ffffff")
        pen.dot(size + 2, color)
        pen.dot(size, color)


def draw_star_glow(pen, cx, cy):
    """绘制树顶星星和光芒"""
    star_y = cy + 165

    # 大范围光晕
    for r in range(80, 0, -5):
        alpha = r / 80
        # 用多个点模拟渐变
        pen.goto(cx, star_y)
        color_val = int(255 * alpha * 0.3)
        pen.dot(r, (255, 255, int(200 * alpha)))

    # 光芒射线
    pen.color("#fff8dc")
    for i in range(16):
        angle = i * 22.5
        length = 60 + (i % 2) * 30

        rad = math.radians(angle)
        end_x = cx + math.cos(rad) * length
        end_y = star_y + math.sin(rad) * length

        pen.penup()
        pen.goto(cx, star_y)
        pen.pendown()
        pen.pensize(2 - (i % 2))
        pen.goto(end_x, end_y)
        pen.penup()

    # 中心亮点
    pen.goto(cx, star_y)
    pen.dot(25, "#fffef0")
    pen.dot(18, "#fffacd")
    pen.dot(12, "#ffffff")


def draw_text(pen, cx, cy):
    """绘制文字"""
    pen.penup()

    # Merry Christmas - 使用手写风格
    pen.goto(cx, cy - 300)
    pen.color("#c9a227")
    try:
        pen.write("Merry Christmas", align="center",
                  font=("Brush Script MT", 42, "italic"))
    except:
        pen.write("Merry Christmas", align="center",
                  font=("Arial", 36, "bold"))

    # 中文
    pen.goto(cx, cy - 345)
    pen.color("#d4af37")
    try:
        pen.write("圣诞快乐", align="center", font=("SimSun", 24, "normal"))
    except:
        pen.write("圣诞快乐", align="center", font=("Arial", 24, "normal"))


def draw_extra_sparkles(pen, cx, cy):
    """绘制额外的闪光点"""
    pen.color("#ffd700")
    for _ in range(100):
        # 在树的范围内随机位置
        y = random.uniform(cy - 240, cy + 150)
        progress = (y - (cy - 240)) / 390
        max_r = 140 * (1 - progress * 0.9)
        x = cx + random.uniform(-max_r, max_r)

        size = random.uniform(1, 3)
        brightness = random.uniform(0.5, 1)

        if brightness > 0.7:
            pen.goto(x, y)
            pen.dot(size, "#ffd700")


def main():
    print("=" * 50)
    print("🎄 正在绘制圣诞树...")
    print("=" * 50)

    cx, cy = 0, -20

    # 主画笔
    tree_pen = create_pen()
    deco_pen = create_pen()
    star_pen = create_pen()
    text_pen = create_pen()
    sparkle_pen = create_pen()

    # 绘制螺旋树
    decorations = draw_spiral_tree(tree_pen, cx, cy, show_animation=True)

    # 绘制装饰
    draw_decorations(deco_pen, decorations)
    screen.update()

    # 绘制额外闪光
    draw_extra_sparkles(sparkle_pen, cx, cy)
    screen.update()

    # 绘制星星
    draw_star_glow(star_pen, cx, cy)
    screen.update()

    # 绘制文字
    draw_text(text_pen, cx, cy)
    screen.update()

    print("✨ 绘制完成！")
    print("🎄 Merry Christmas! 圣诞快乐！")

    # 添加闪烁动画
    frame = 0
    blink_pen = create_pen()

    try:
        while True:
            blink_pen.clear()

            # 随机闪烁一些点
            for _ in range(20):
                y = random.uniform(cy - 240, cy + 150)
                progress = (y - (cy - 240)) / 390
                max_r = 140 * (1 - progress * 0.9)
                x = cx + random.uniform(-max_r, max_r)

                if random.random() > 0.5:
                    blink_pen.goto(x, y)
                    colors = ["#ffffff", "#ffd700", "#ff6b6b", "#4ecdc4"]
                    blink_pen.dot(random.randint(2, 5), random.choice(colors))

            screen.update()
            time.sleep(0.1)
            frame += 1

    except turtle.Terminator:
        pass
    except KeyboardInterrupt:
        print("\n再见！Merry Christmas!")


if __name__ == "__main__":
    main()
    screen.mainloop()
