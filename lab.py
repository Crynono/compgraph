def point_in_polygon(y, x, vertices):
    n = len(vertices)
    inside = False
    j = n - 1  

    for i in range(n):
        yi, xi = vertices[i]
        yj, xj = vertices[j]

        if ((yi > y) != (yj > y)) and \
           (x < (xj - xi) * (y - yi) / (yj - yi + 1e-8) + xi):
            inside = not inside

        j = i

    return inside

class Quad:
    def __init__(self, vertices, colors=None):
        self.vertices = vertices  # [(y0,x0), (y1,x1), ...]
        if colors is None:
            # Если цвета не заданы — генерируем случайные для каждой вершины
            self.colors = [np.random.randint(50, 255, size=3) for _ in range(len(vertices))]
        else:
            self.colors = colors  # список из N цветов (по числу вершин)

    def draw_filled_flat(self, vp, color):
      
        if len(self.vertices) < 3:
            return

        
        ys = [v[0] for v in self.vertices]
        xs = [v[1] for v in self.vertices]
        y_min = int(max(0, min(ys)))
        y_max = int(min(vp.shape[0] - 1, max(ys)))
        x_min = int(max(0, min(xs)))
        x_max = int(min(vp.shape[1] - 1, max(xs)))

        
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if point_in_polygon(y, x, self.vertices):
                    vp[y, x] = color

    def draw_filled_gradient(self, vp):
        fill_polygon_with_gradient(vp, self.vertices, self.colors)

import numpy as np
import matplotlib.pyplot as plt


# управление шумом
noise_amount=50
# управление отображением
# all - отображение всего
# border - отображение только граней
# points - отоброжение только вершин
mode = 'border'

mode_fill = "all_gradient"   # варианты: 
                                # - "random_flat"
                                # - "random_gradient"
                                # - "all_flat"
                                # - "all_gradient"

h= 1000
w= 1000

rad = 400
d = 20
vp = np.full((h,w,3), 3, dtype="uint8")

nx = 5
ny = 5


step_x = w//nx
step_y = h//ny

center_x = w // 2

center_y = h // 2




# --- 1. ГЕНЕРАЦИЯ СЕТКИ ---
points = []
for i in (-1, 1):
    for j in (-1, 1):
        px = center_x + j * rad
        py = center_y + i * rad
        points.append((py, px))

levels = []
x_0, y_0 = points[0]
for i in range(ny):
    current_level = []
    for j in range(nx):
        x = x_0 + j * step_x
        y = y_0 + i * step_y
        current_level.append((y, x))
    levels.append(current_level)

# --- 2. ФИЛЬТРАЦИЯ ВНУТРЕННИХ ТОЧЕК (gud) ---
gud = []
for row in levels:
    for (y, x) in row:
        r = np.sqrt((x - center_x)**2 + (y - center_y)**2)
        if r <= rad:  # упрощённое условие: внутри круга
            gud.append((y, x))

# --- 3. ПОИСК ГРАНИЧНЫХ ТОЧЕК (border) ---
border = []

# Горизонтальные линии
for i in range(ny + 1):
    y_line = center_y - (ny // 2) * step_y + i * step_y
    if not (0 <= y_line < h):
        continue
    dy = y_line - center_y
    dx_sq = rad**2 - dy**2
    if dx_sq > 0:
        dx = np.sqrt(dx_sq)
        x1 = int(center_x - dx)
        x2 = int(center_x + dx)
        if 0 <= x1 < w:
            border.append((y_line, x1))
        if 0 <= x2 < w:
            border.append((y_line, x2))

# Вертикальные линии
for j in range(nx + 1):
    x_line = center_x - (nx // 2) * step_x + j * step_x
    if not (0 <= x_line < w):
        continue
    dx = x_line - center_x
    dy_sq = rad**2 - dx**2
    if dy_sq > 0:
        dy = np.sqrt(dy_sq)
        y1 = int(center_y - dy)
        y2 = int(center_y + dy)
        if 0 <= y1 < h:
            border.append((y1, x_line))
        if 0 <= y2 < h:
            border.append((y2, x_line))

# --- 4. ОБЪЕДИНЯЕМ И СОРТИРУЕМ ---
allpoints = list(set(gud + border))
allpoints_set = set(allpoints)

# --- 5. ГРУППИРУЕМ ПО УРОВНЯМ Y ---
tolerance = step_y * 0.6
center_y_line_start = center_y - (ny // 2) * step_y
level_centers_y = [center_y_line_start + i * step_y for i in range(ny)]

levels_by_y = []
for cy in level_centers_y:
    row = []
    for (y, x) in allpoints:
        if abs(y - cy) <= tolerance:
            row.append((y, x))
    row.sort(key=lambda pt: pt[1])  # по x
    if row:
        levels_by_y.append(row)

levels_by_y.sort(key=lambda row: row[0][0])  # по возрастанию y


# --- 6. ЗАШУМЛЯЕМ ВНУТРЕННИЕ ТОЧКИ ---

border_set = set(border)

for row in levels_by_y:
    for idx, (y, x) in enumerate(row):
        if (y, x) not in border_set:
            dx = np.random.randint(-noise_amount, noise_amount + 1)
            dy = np.random.randint(-noise_amount, noise_amount + 1)
            new_x = np.clip(x + dx, 0, w - 1)
            new_y = np.clip(y + dy, 0, h - 1)
            row[idx] = (new_y, new_x)



# -----------------------------------------
phase_x = np.random.uniform(0, 2*np.pi)
phase_y = np.random.uniform(0, 2*np.pi)
freq_x = np.random.uniform(0.005, 0.02)
freq_y = np.random.uniform(0.005, 0.02)
color_shift = np.random.randint(0, 360)

color_map={}

for row in levels_by_y:
    for y, x in row:
        # Плавный цвет, зависящий от x, y + случайные параметры
        r = 128 + 127 * np.sin(freq_x * x + phase_x)
        g = 128 + 127 * np.sin(freq_y * y + phase_y)
        b = 128 + 127 * np.sin(freq_x * x + freq_y * y + phase_x + phase_y)
        
        color_map[(y, x)] = np.clip([r, g, b], 0, 255).astype(np.uint8)

#---------- Полигоны---------------


quads = []

for i in range(len(levels_by_y) - 1):
    top_row = levels_by_y[i]
    bot_row = levels_by_y[i+1]

    if (len(top_row) < len(bot_row)):
        for j in range(3):
            if (j == 0):
                tl = top_row[j]
                tr = bot_row[j+1]
                br = bot_row[j+1]
                bl = bot_row[j]
            elif (j>= 1 and j<2):
                tl = top_row[j-1]
                tr = top_row[j]
                br = bot_row[j+1]
                bl = bot_row[j]
                
            else:
                tl = top_row[j-1]
                tr = top_row[j]
                br = bot_row[j+1]
                bl = bot_row[j]

                tri_tl = top_row[j]
                tri_tr = bot_row[j+2]
                tri_br= bot_row[j+2]
                tri_bl= bot_row[j+1]
                tri_vertices= [
                    (tri_tl[0], tri_tl[1]),
                    (tri_tr[0], tri_tr[1]),
                    (tri_br[0], tri_br[1]),
                    (tri_bl[0], tri_bl[1])]
                # Берём цвета из глобальной карты
                colors = [color_map[v] for v in tri_vertices]

                tri_quad = Quad(tri_vertices,colors)
                quads.append(tri_quad)
                
            vertices = [
                (tl[0], tl[1]),
                (tr[0], tr[1]),
                (br[0], br[1]),
                (bl[0], bl[1])]
            colors = [color_map[v] for v in vertices]
            quad = Quad(vertices,colors)
            
            quads.append(quad)
    elif (len(bot_row) < len(top_row)):
        for j in range(3):
            if (j == 0) :
                tl = top_row[j]
                tr = top_row[j+1]
                br = bot_row[j]
                bl = top_row[j]
            elif (j>=1 and j<2):
                tl = top_row[j]
                tr = top_row[j+1]
                br = bot_row[j]
                bl = bot_row[j-1]
            else:
                tl = top_row[j]
                tr = top_row[j+1]
                br = bot_row[j]
                bl = bot_row[j-1]

                tri_tl = top_row[j+1]
                tri_tr = top_row[j+2]
                tri_br= top_row[j+2]
                tri_bl= bot_row[j]
                tri_vertices= [
                    (tri_tl[0], tri_tl[1]),
                    (tri_tr[0], tri_tr[1]),
                    (tri_br[0], tri_br[1]),
                    (tri_bl[0], tri_bl[1])]
                colors = [color_map[v] for v in tri_vertices]
                tri_quad = Quad(tri_vertices,colors)
                
                quads.append(tri_quad)
            vertices = [
                (tl[0], tl[1]),
                (tr[0], tr[1]),
                (br[0], br[1]),
                (bl[0], bl[1])]
            #print(vertices)
            colors = [color_map[v] for v in vertices]
            quad = Quad(vertices,colors)
            
            quads.append(quad)
    else:
        for j in range(len(top_row)-1):
            tl = top_row[j]
            tr = top_row[j+1]
            br = bot_row[j+1]
            bl = bot_row[j]


            vertices = [
                (tl[0], tl[1]),
                (tr[0], tr[1]),
                (br[0], br[1]),
                (bl[0], bl[1])]
            #print(vertices)
            colors = [color_map[v] for v in vertices]
            quad = Quad(vertices,colors)
            
            quads.append(quad)


# --- 7. СОЗДАЁМ КОНТУР ИЗ border ---
def angle_from_center(point):
    y, x = point
    return np.arctan2(y - center_y, x - center_x)

sorted_border = sorted(border, key=angle_from_center)





# --- ФУНКЦИЯ РИСОВАНИЯ ЛИНИИ ---
def draw_line(vp, x0, y0, x1, y1, color, tolsh=10):
    h, w = vp.shape[:2]
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
    if x0 > x1:
        x0, x1 = x1, x0
        y0, y1 = y1, y0

    dx = x1 - x0
    dy = abs(y1 - y0)
    dx2, dy2 = dx * 2, dy * 2
    d = -dx
    y_step = 1 if y0 < y1 else -1
    y, x = y0, x0

    while x <= x1:
        xp, yp = (y, x) if steep else (x, y)
        if 0 <= yp < h and 0 <= xp < w:
            vp[yp-tolsh:yp+tolsh, xp-tolsh:xp+tolsh] = color
        d += dy2
        if d > 0:
            y += y_step
            d -= dx2
        x += 1

#-------------Рисвоание линии с интерполяцией-------------------
'''
def draw_line_with_gradient(x0, y0, x1, y1, clr0, clr1, vp):
    import cv2
    h, w = vp.shape[:2]
    
    
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
        clr0, clr1 = np.copy(clr0), np.copy(clr1)

    if x0 > x1:
        x0, y0, x1, y1 = x1, y1, x0, y0
        clr0, clr1 = clr1, clr0

    dx = x1 - x0
    dy = abs(y1 - y0)
    dclr = (clr1 - clr0) / max(dx, 1)  # шаг изменения цвета
    current_clr = clr0.astype(float)

    y_step = 1 if y0 < y1 else -1
    y = y0
    d = -dx
    for x in range(x0, x1 + 1):
        xp, yp = (y, x) if steep else (x, y)
        if 0 <= xp < w and 0 <= yp < h:
            vp[yp, xp] = current_clr.astype(np.uint8)
        d += dy
        if d > 0:
            y += y_step
            d -= dx
        current_clr += dclr
        current_clr = np.clip(current_clr, 0, 255)'''
#-----------------Растеризация-----------------------

def rasterize_edges(vertices, colors, h, w):
    edge_data = {}  # будем возвращать сразу в нужном формате

    n = len(vertices)
    for i in range(n):
        # Берём i-ю и (i+1)-ю вершину (замыкаем полигон)
        y0, x0 = vertices[i]
        y1, x1 = vertices[(i + 1) % n]
        clr0 = np.array(colors[i], dtype=float)
        clr1 = np.array(colors[(i + 1) % n], dtype=float)

        # Определяем, нужно ли менять x и y местами (steep)
        steep = abs(y1 - y0) > abs(x1 - x0)
        if steep:
            x0, y0, x1, y1 = y0, x0, y1, x1

        # Рисуем всегда слева направо
        if x0 > x1:
            x0, x1 = x1, x0
            y0, y1 = y1, y0
            clr0, clr1 = clr1, clr0

        dx = x1 - x0
        dy = abs(y1 - y0)
        dclr = (clr1 - clr0) / max(dx, 1)  # шаг цвета на пиксель по x
        current_clr = clr0.copy()

        y_step = 1 if y0 < y1 else -1
        y_curr = y0
        d = -dx  # ошибка для Bresenham

        # Проходим по всем x от x0 до x1
        for x_curr in range(int(x0), int(x1) + 1):
            # Восстанавливаем настоящие координаты
            real_x = y_curr if steep else x_curr
            real_y = x_curr if steep else y_curr

            # Проверяем границы изображения
            if 0 <= real_x < w and 0 <= real_y < h:
                # Сохраняем точку по Y
                if real_y not in edge_data:
                    edge_data[real_y] = {'xs': [], 'clrs': []}
                edge_data[real_y]['xs'].append(real_x)
                edge_data[real_y]['clrs'].append(current_clr.copy())

            # Обновляем y при необходимости (Bresenham)
            d += dy
            if d > 0:
                y_curr += y_step
                d -= dx

            # Обновляем цвет
            current_clr += dclr
            current_clr = np.clip(current_clr, 0, 255)

    return edge_data
#----------------------------------------

def fill_polygon_with_gradient(vp, vertices, colors):
    if len(vertices) < 3:
        return

    h, w = vp.shape[:2]

    # --- 1. Растеризуем рёбра с помощью общей функции ---
    edge_data = rasterize_edges(vertices, colors, h, w)

    if not edge_data:
        return

    # --- 2. Определяем диапазон строк (y) ---
    y_min = min(edge_data.keys())
    y_max = max(edge_data.keys())

    # --- 3. Заливаем по строкам ---
    for y in range(y_min, y_max + 1):
        if y not in edge_data:
            continue

        xs = edge_data[y]['xs']
        clrs = edge_data[y]['clrs']

        if len(xs) < 2:
            continue

        # Находим левую и правую границы
        x_min = min(xs)
        x_max = max(xs)

        # Находим цвета на границах
        idx_left = xs.index(x_min)
        idx_right = xs.index(x_max)
        clr_left = clrs[idx_left]
        clr_right = clrs[idx_right]

        # Если вырожденная строка
        if x_min == x_max:
            vp[y, x_min] = np.clip(clr_left, 0, 255).astype(np.uint8)
            continue

        # Интерполируем цвет по горизонтали
        dx = x_max - x_min
        d_clr = (clr_right - clr_left) / max(dx, 1)

        current_clr = clr_left.copy()
        for x in range(x_min, x_max + 1):
            if 0 <= x < w:
                vp[y, x] = np.clip(current_clr, 0, 255).astype(np.uint8)
            current_clr += d_clr
#-----------------------------------------

def get_translation_matrix(dx, dy):
    return np.array([
        [1, 0, 0],
        [0, 1, 0],
        [dx, dy, 1]
    ])
#----------------------------------------
def get_scale_matrix(sx, sy):
    return np.array([
        [sx, 0, 0],
        [0, sy, 0],
        [0, 0, 1]
    ])
#----------------------------------------

def get_rotation_matrix(angle_deg):
    angle_rad = np.radians(angle_deg)
    s, c = np.sin(angle_rad), np.cos(angle_rad)
    return np.array([
        [c, -s, 0],
        [s, c, 0],
        [0, 0, 1]
    ])
#----------------------------------------
def apply_affine(vertices, transform_matrix):
    new_vertices = []
    for y, x in vertices:
        # Переводим в однородные координаты: [x, y, 1]
        point = np.array([x, y, 1])
        # Умножаем на матрицу
        transformed = point @ transform_matrix
        # Новые координаты
        x_new, y_new, w_new = transformed
        # Делим на w (важно при перспективе, но здесь w=1)
        x_final = int(x_new / w_new)
        y_final = int(y_new / w_new)
        new_vertices.append((y_final, x_final))
    return new_vertices

#-----------------------------------------

if mode_fill == "random_flat":
    if quads:
        poly = np.random.choice(quads)
        color = poly.colors[0]  # цвет первой вершины
        poly.draw_filled_flat(vp, color)
        

elif mode_fill == "random_gradient":
    if quads:
        poly = np.random.choice(quads)
        poly.draw_filled_gradient(vp)
       

elif mode_fill == "all_flat":
    for poly in quads:
        color = poly.colors[0]
        poly.draw_filled_flat(vp, color)
   

elif mode_fill == "all_gradient":
    for poly in quads:
        poly.draw_filled_gradient(vp)
    

#-----------------------------------------
tolsh_line = 3

# 1. Рисуем контур из sorted_border
for idx in range(len(sorted_border)):
    y1, x1 = sorted_border[idx]
    y2, x2 = sorted_border[(idx + 1) % len(sorted_border)]
    color = np.random.randint(50, 250, 3)
    if mode == 'all' or mode == 'border':
        draw_line(vp,x1, y1, x2, y2, color, tolsh_line)

# 2. Рисуем горизонтальные линии в levels_by_y
for row in levels_by_y:
    for k in range(len(row) - 1):
        y1, x1 = row[k]
        y2, x2 = row[k+1]
        color = np.random.randint(50, 250, 3)
        if mode == 'all' or mode == 'border':
            draw_line(vp, x1, y1, x2, y2, color, tolsh=tolsh_line)

# 3. Рисуем вертикальные линии между уровнями
for i in range(len(levels_by_y) - 1):
    current_row = levels_by_y[i]
    next_row = levels_by_y[i + 1]
    for (y1, x1) in current_row:
        closest = min(next_row, key=lambda pt: abs(pt[1] - x1))
        y2, x2 = closest
        if abs(x2 - x1) < step_x * 0.8:
            color = np.random.randint(50, 250, 3)
            if mode == 'all' or mode == 'border':
                draw_line(vp, x1, y1, x2, y2, color, tolsh=tolsh_line)

# 4. Рисуем все точки
# 4. Рисуем ТОЛЬКО ЗАШУМЛЁННЫЕ ТОЧКИ из levels_by_y (уже с новыми координатами)
drawn_points = set()  # чтобы не дублировать

for row in levels_by_y:
    for (y, x) in row:
        if (y, x) not in drawn_points:
            if mode == 'all' or mode == 'points':
                vp[y-d:y+d, x-d:x+d] = np.random.randint(50, 250, 3)
            drawn_points.add((y, x))

'''        
for poly in quads:
    old_vert = poly.vertices
    
    # Находим центр полигона
    xs = [x for y, x in old_vert]
    ys = [y for y, x in old_vert]
    cx = int(np.mean(xs))
    cy = int(np.mean(ys))
    
    # Матрицы: перенос в центр → масштаб → поворот → обратно
    T1 = get_translation_matrix(-cx, -cy)   # в начало
    S  = get_scale_matrix(0.5,0.5) 
    R = get_rotation_matrix(90)
    # повернуть на 45°
    T2 = get_translation_matrix(cx, cy)    # назад
    
    # Общее преобразование
    transform =   S 
    new_vert = apply_affine(old_vert,transform)
    transformed_quad = Quad(new_vert,poly.colors)
    transformed_quad.draw_filled_gradient(vp)
print(f"Создано полигонов: {len(quads)}") '''

plt.imshow(vp)
plt.axis('off')
plt.show()
