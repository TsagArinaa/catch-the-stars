import tkinter as tk
import random
import math

# ОКНО
root = tk.Tk()
root.title("Ловим звёзды! ⭐")
WIDTH, HEIGHT = 500, 600
canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#0a0a2a",
                   highlightthickness=0)
canvas.pack()

# ФОН
for i in range(40):
    shade = 10 + i // 2
    canvas.create_rectangle(0, i * 15, WIDTH, (i + 1) * 15,
                            fill=f"#{shade:02x}{shade:02x}{shade + 30:02x}",
                            outline="")
canvas.create_oval(400, 50, 460, 110, fill="#fff8dc", outline="")
for _ in range(60):
    x, y = random.randint(0, WIDTH), random.randint(0, 400)
    canvas.create_oval(x, y, x + 2, y + 2, fill="white", outline="")

# ПАНЕЛЬ СЧЁТА
GOAL = 25
canvas.create_rectangle(0, 0, WIDTH, 40, fill="#000000", outline="")
score_text = canvas.create_text(15, 20, text=f"⭐ 0 / {GOAL}", anchor="w",
                                fill="white", font=("Arial", 16, "bold"))
lives_text = canvas.create_text(WIDTH - 15, 20, text="❤❤❤", anchor="e",
                                fill="#ff4d6d", font=("Arial", 16, "bold"))

# КОРЗИНА
basket_x = 200
basket = canvas.create_rectangle(basket_x, 550, basket_x + 100, 580,
                                  fill="#ff9500", outline="#ffd700", width=3)

# ЗВЕЗДА
def draw_star(x, y, r=14):
    pts = []
    for i in range(10):
        ang = i * 36 * math.pi / 180
        rad = r if i % 2 == 0 else r // 2
        pts += [x + rad * math.sin(ang), y - rad * math.cos(ang)]
    return pts

star_x, star_y, speed = 250, -30, 4
star = canvas.create_polygon(draw_star(star_x, star_y), fill="#ffe14d",
                             outline="#ffae00", width=2)

# УПРАВЛЕНИЕ 
keys = {"left": False, "right": False}

def on_key(event, pressed):
    if event.keysym == "Left":
        keys["left"] = pressed
    if event.keysym == "Right":
        keys["right"] = pressed

root.bind("<KeyPress>",   lambda e: on_key(e, True))
root.bind("<KeyRelease>", lambda e: on_key(e, False))

# СОСТОЯНИЕ ИГРЫ
score, lives, game_over = 0, 3, False
star_caught = False

def update_panel():
    canvas.itemconfig(score_text, text=f"⭐ {score} / {GOAL}")
    canvas.itemconfig(lives_text, text="🖤" * lives + "💔" * (3 - lives))

# ЧАСТИЦЫ
particles = []

def explode(x, y):
    for _ in range(12):
        dx, dy = random.uniform(-4, 4), random.uniform(-4, 4)
        p = canvas.create_oval(x - 3, y - 3, x + 3, y + 3,
                               fill=random.choice(["#ffe14d", "#ff9500", "#ff4d6d"]),
                               outline="")
        particles.append([p, dx, dy, 12])

def update_particles():
    for p in particles[:]:
        canvas.move(p[0], p[1], p[2])
        p[3] -= 1
        if p[3] <= 0:
            canvas.delete(p[0])
            particles.remove(p)

# ЭКРАНЫ
def show_screen(title, subtitle, color):
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#000000", outline="",
                            tags="screen")
    canvas.create_text(WIDTH // 2, HEIGHT // 2 - 40, text=title, fill=color,
                       font=("Arial", 34, "bold"), tags="screen")
    canvas.create_text(WIDTH // 2, HEIGHT // 2 + 20, text=subtitle, fill="white",
                       font=("Arial", 16), tags="screen")
    canvas.create_text(WIDTH // 2, HEIGHT // 2 + 80,
                       text="Нажми R, чтобы играть снова",
                       fill="#aaaaff", font=("Arial", 13), tags="screen")

def end_game(won):
    global game_over
    game_over = True
    if won:
        show_screen("🏆 ПОБЕДА!", f"Ты поймал все {GOAL} звёзд!", "#ffe14d")
    else:
        show_screen("💥 GAME OVER", f"Очки: {score}. Попробуй ещё!", "#ff4d6d")

# СБРОС ЗВЕЗДЫ 
def reset_star():
    global star_x, star_y, star_caught
    star_x, star_y = random.randint(40, WIDTH - 40), -30
    star_caught = False
    canvas.coords(star, draw_star(star_x, star_y))
    canvas.itemconfig(star, state="normal")

# РЕСТАРТ
def restart(event=None):
    global game_over, score, lives, speed, star_caught
    canvas.delete("screen")
    game_over = False
    score = 0
    lives = 3
    speed = 4
    star_caught = False
    reset_star()
    update_panel()

root.bind("r", restart)

# ГЛАВНЫЙ ЦИКЛ
def game_loop():
    global basket_x, star_y, score, lives, speed, star_caught

    if game_over:
        root.after(50, game_loop)
        return

    # движение корзины
    if keys["left"] and basket_x > 0:
        basket_x -= 7
    if keys["right"] and basket_x < WIDTH - 100:
        basket_x += 7
    canvas.coords(basket, basket_x, 550, basket_x + 100, 580)

    # падение звезды
    star_y += speed
    canvas.coords(star, draw_star(star_x, star_y))

    # ЛОВЛЯ
    if (not star_caught
            and star_y >= 550
            and basket_x - 15 <= star_x <= basket_x + 115):
        star_caught = True
        score += 1
        speed += 0.15
        explode(star_x, 565)
        canvas.itemconfig(star, state="hidden")
        update_panel()
        if score >= GOAL:
            end_game(True)
        else:
            root.after(300, reset_star)

    # ПРОМАХ
    elif star_y > HEIGHT and not star_caught:
        lives -= 1
        update_panel()
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#ff4d6d",
                                outline="", stipple="gray50", tags="flash")
        root.after(120, lambda: canvas.delete("flash"))
        if lives <= 0:
            end_game(False)
        else:
            reset_star()

    update_particles()
    root.after(20, game_loop)

# СТАРТ
update_panel()
reset_star()
game_loop()
root.mainloop()