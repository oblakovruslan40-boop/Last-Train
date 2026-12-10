import os, math, random, struct, tempfile, wave, json
from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

def rgba255(r, g, b, a=255):
    return Color(r / 255.0, g / 255.0, b / 255.0, a / 255.0)

# ============================================================
# 0. ЗВУКИ И СКРИМЕР
# ============================================================
SFX_DIR = tempfile.mkdtemp(prefix='last_train_sfx_')
SAMPLE_RATE = 22050
SAVE_PATH = os.path.join(os.path.expanduser('~'), '.last_train_save.json')

def _write_wav(filename, samples, sr=SAMPLE_RATE):
    path = os.path.join(SFX_DIR, filename)
    try:
        with wave.open(path, 'w') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes(b''.join(struct.pack('<h', int(max(-1.0, min(1.0, s))*32767)) for s in samples))
    except Exception: pass
    return path

def _gen_shotgun():
    n = int(SAMPLE_RATE * 0.45)
    return [((random.random()*2-1)*0.7 + math.sin(2*math.pi*75*t)*0.7 + ((random.random()*2-1)*0.4 if t<0.03 else 0)) * math.exp(-t*14.0) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_footstep():
    n = int(SAMPLE_RATE * 0.14)
    return [((random.random()*2-1)*0.6 + math.sin(2*math.pi*120*t)*0.3) * math.exp(-t*28.0) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_crackle():
    n = int(SAMPLE_RATE * 1.2)
    return [(random.random()*2-1)*0.12 + (0.85 if random.random()<0.008 else 0) + math.sin(2*math.pi*55*t)*0.04 for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_drag():
    n = int(SAMPLE_RATE * 0.9)
    return [((random.random()*2-1)*0.25 + math.sin(2*math.pi*3000*t)*0.03) * math.sin(math.pi*t/0.9) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_whisper():
    n = int(SAMPLE_RATE * 1.6)
    return [((math.sin(2*math.pi*55*t)*0.25 + math.sin(2*math.pi*82.5*t)*0.15) + (random.random()*2-1)*0.12*((math.sin(2*math.pi*2.5*t)+1)*0.5)) * math.sin(math.pi*t/1.6) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_scream():
    n = int(SAMPLE_RATE * 1.5)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 400 - t * 150
        s = math.sin(2*math.pi*freq*t) * 0.8 + (random.random()*2-1) * 0.3
        if random.random() < 0.1: s += (random.random()*2-1) * 1.5
        out.append(s * min(1.0, (1.5 - t) * 2))
    return out

def _gen_click():
    n = int(SAMPLE_RATE * 0.06)
    return [(math.sin(2*math.pi*900*t)*0.5 + (random.random()*2-1)*0.25) * math.exp(-t*55.0) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_pickup():
    n = int(SAMPLE_RATE * 0.16)
    return [(math.sin(2*math.pi*(420 + 480*t)*t)*0.45 + (random.random()*2-1)*0.15) * math.exp(-t*18.0) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_door():
    n = int(SAMPLE_RATE * 0.35)
    return [(math.sin(2*math.pi*(110 - 90*t)*t)*0.65 + (random.random()*2-1)*0.35) * math.exp(-t*9.0) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_reload():
    n = int(SAMPLE_RATE * 0.28)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        c1 = math.exp(-((t-0.04)**2)/0.0002) * (math.sin(2*math.pi*1200*t)*0.5 + (random.random()*2-1)*0.3)
        c2 = math.exp(-((t-0.18)**2)/0.00025) * (math.sin(2*math.pi*850*t)*0.6 + (random.random()*2-1)*0.3)
        out.append(c1 + c2)
    return out

def _gen_generator():
    n = int(SAMPLE_RATE * 1.4)
    return [((math.sin(2*math.pi*48*t)*0.5 + math.sin(2*math.pi*96*t)*0.25 + (random.random()*2-1)*0.15) * min(1.0, t*2.5) * min(1.0, (1.4-t)*2.0)) for t in [i/SAMPLE_RATE for i in range(n)]]

def _gen_wind():
    n = int(SAMPLE_RATE * 2.4)
    return [((random.random()*2-1)*0.14 * (0.5 + 0.5*math.sin(2*math.pi*0.7*t)) + math.sin(2*math.pi*68*t)*0.05) * math.sin(math.pi*t/2.4) for t in [i/SAMPLE_RATE for i in range(n)]]

WAV_SHOTGUN = _write_wav('shotgun.wav', _gen_shotgun())
WAV_FOOTSTEP = _write_wav('footstep.wav', _gen_footstep())
WAV_CRACKLE = _write_wav('crackle.wav', _gen_crackle())
WAV_DRAG = _write_wav('drag.wav', _gen_drag())
WAV_WHISPER = _write_wav('whisper.wav', _gen_whisper())
WAV_SCREAM = _write_wav('scream.wav', _gen_scream())
WAV_CLICK = _write_wav('click.wav', _gen_click())
WAV_PICKUP = _write_wav('pickup.wav', _gen_pickup())
WAV_DOOR = _write_wav('door.wav', _gen_door())
WAV_RELOAD = _write_wav('reload.wav', _gen_reload())
WAV_GENERATOR = _write_wav('generator.wav', _gen_generator())
WAV_WIND = _write_wav('wind.wav', _gen_wind())

sfx_shotgun = Audio(WAV_SHOTGUN, autoplay=False, volume=0.8)
sfx_footstep = Audio(WAV_FOOTSTEP, autoplay=False, volume=0.3)
sfx_crackle = Audio(WAV_CRACKLE, autoplay=False, volume=0.4)
sfx_drag = Audio(WAV_DRAG, autoplay=False, volume=0.6)
sfx_whisper = Audio(WAV_WHISPER, autoplay=False, volume=0.5)
sfx_scream = Audio(WAV_SCREAM, autoplay=False, volume=1.0)
sfx_click = Audio(WAV_CLICK, autoplay=False, volume=0.5)
sfx_pickup = Audio(WAV_PICKUP, autoplay=False, volume=0.55)
sfx_door = Audio(WAV_DOOR, autoplay=False, volume=0.7)
sfx_reload = Audio(WAV_RELOAD, autoplay=False, volume=0.65)
sfx_generator = Audio(WAV_GENERATOR, autoplay=False, volume=0.75)
sfx_wind = Audio(WAV_WIND, autoplay=False, volume=0.35)

SFX_BASE_VOLUMES = [
    (sfx_shotgun, 0.8),
    (sfx_footstep, 0.3),
    (sfx_crackle, 0.4),
    (sfx_drag, 0.6),
    (sfx_whisper, 0.5),
    (sfx_scream, 1.0),
    (sfx_click, 0.5),
    (sfx_pickup, 0.55),
    (sfx_door, 0.7),
    (sfx_reload, 0.65),
    (sfx_generator, 0.75),
    (sfx_wind, 0.35),
]

def play_sound(sfx):
    if sfx: sfx.play()

# ============================================================
# 1. УТИЛИТЫ ДЛЯ МЕШЕЙ И ПРОЦЕДУРНЫХ ТЕКСТУР
# ============================================================
def cross_vec3(a, b): return Vec3(a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x)

def add_box_to_mesh(mesh, cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx*0.5, sy*0.5, sz*0.5
    p = [Vec3(cx-hx, cy-hy, cz-hz), Vec3(cx+hx, cy-hy, cz-hz), Vec3(cx+hx, cy+hy, cz-hz), Vec3(cx-hx, cy+hy, cz-hz),
         Vec3(cx-hx, cy-hy, cz+hz), Vec3(cx+hx, cy-hy, cz+hz), Vec3(cx+hx, cy+hy, cz+hz), Vec3(cx-hx, cy+hy, cz+hz)]
    quads = [((p[0],p[1],p[2],p[3]),Vec3(0,0,-1)),((p[5],p[4],p[7],p[6]),Vec3(0,0,1)),((p[4],p[0],p[3],p[7]),Vec3(-1,0,0)),((p[1],p[5],p[6],p[2]),Vec3(1,0,0)),((p[3],p[2],p[6],p[7]),Vec3(0,1,0)),((p[4],p[5],p[1],p[0]),Vec3(0,-1,0))]
    for verts, norm in quads:
        idx = len(mesh.vertices); mesh.vertices.extend(verts); mesh.normals.extend([norm]*4)
        mesh.triangles.extend([(idx, idx+1, idx+2), (idx, idx+2, idx+3)])

def add_pyramid_to_mesh(mesh, cx, base_y, cz, base_size, height):
    hx, hz = base_size*0.5, base_size*0.5
    apex = Vec3(cx, base_y+height, cz)
    base = [Vec3(cx-hx, base_y, cz-hz), Vec3(cx+hx, base_y, cz-hz), Vec3(cx+hx, base_y, cz+hz), Vec3(cx-hx, base_y, cz+hz)]
    for i in range(4):
        p1, p2 = base[i], base[(i+1)%4]
        idx = len(mesh.vertices); mesh.vertices.extend([apex, p1, p2])
        n = cross_vec3(p1-apex, p2-apex).normalized(); mesh.normals.extend([n, n, n]); mesh.triangles.append((idx, idx+1, idx+2))

def _make_clean_texture(base_rgb, variance=7, size=128, wood_lines=False, brick_lines=False, grime=False, seed=101):
    try:
        from PIL import Image
        rng = random.Random(seed)
        img = Image.new('RGB', (size, size), base_rgb)
        px = img.load()
        for y in range(size):
            row_shift = rng.randint(-variance, variance) if wood_lines and y % 8 == 0 else 0
            is_mortar_y = brick_lines and (y % 16 == 0)
            brick_row = y // 16
            for x in range(size):
                is_mortar_x = brick_lines and ((x + (16 if brick_row % 2 else 0)) % 32 == 0)
                if is_mortar_y or is_mortar_x:
                    n = -18 + rng.randint(-4, 4)
                else:
                    n = rng.randint(-variance, variance) + row_shift
                if grime and rng.random() < 0.04:
                    n -= rng.randint(8, 22)
                px[x, y] = (
                    max(0, min(255, base_rgb[0] + n)),
                    max(0, min(255, base_rgb[1] + n)),
                    max(0, min(255, base_rgb[2] + n)),
                )
        return Texture(img)
    except Exception:
        return None

def create_volumetric_item(pos, kind, col):
    e = Entity(position=pos)
    if kind in ['water', 'pickles']:
        Entity(parent=e, model='cylinder', scale=(0.15, 0.25, 0.15), color=rgba255(50,50,200,200) if kind=='water' else rgba255(50,150,50,255), collider='box', name=f'item_{kind}')
        Entity(parent=e, model='sphere', scale=(0.08, 0.05, 0.08), position=(0, 0.15, 0), color=color.white)
    else:
        Entity(parent=e, model='cube', scale=(0.25, 0.3, 0.25), color=col, collider='box', name=f'item_{kind}')
    return e

# ============================================================
# 2. ЗАСТАВКА, ПЕРЕМЕННЫЕ И ГЛАВНОЕ МЕНЮ
# ============================================================
app = Ursina(title='LastTrain — HardCode DV', borderless=False)
window.fps_counter.enabled = False
window.entity_counter.enabled = False
window.collider_counter.enabled = False
window.exit_button.enabled = False
window.vsync = False

tex_ground = _make_clean_texture((58, 76, 46), variance=10, size=128, grime=True, seed=11)
tex_asphalt = _make_clean_texture((44, 46, 52), variance=8, size=128, grime=True, seed=22)
tex_wood = _make_clean_texture((102, 70, 46), variance=9, size=128, wood_lines=True, grime=True, seed=33)
tex_brick = _make_clean_texture((84, 86, 92), variance=8, size=128, brick_lines=True, grime=True, seed=44)
tex_metal = _make_clean_texture((72, 76, 82), variance=9, size=128, wood_lines=True, grime=True, seed=55)
tex_rust = _make_clean_texture((92, 58, 44), variance=11, size=128, grime=True, seed=66)

game_over = False; inv_open = False; death_sequence = 0
splash_active = True; menu_active = False; settings_open = False; has_started_game = False
master_volume = 1.0; mouse_sens = 40.0
fps_counter_enabled = False; fps_frames = 0; fps_timer = 0.0

day = 1; game_hour = 18.0; TIME_SPEED = 1.0 / 120.0
hp, hunger, thirst, stress, warmth = 100.0, 80.0, 80.0, 15.0, 100.0
has_flashlight = False; flashlight_on = False; has_shotgun = False; ammo_loaded = 0; ammo_reserve = 0
has_diesel_can = False; gen_fueled = False; gen_running = False; tv_timer = 0.0; tv_stage = 0
lamp_lit_time = 0.0; stove_lit_time = 0.0; door_closed = False; door_hp = 100.0; radio_stage = 0
smoking_active = False; smoking_timer = 0.0; smoke_spawn_timer = 0.0; SMOKING_DURATION = 4.0

footstep_cooldown = 0.0; crackle_cooldown = 0.0; wind_cooldown = 0.0; observer_spawn_timer = 12.0; ui_update_timer = 0.0; raycast_timer = 0.0
bob_timer = 0.0; vhs_bar_y = 0.6; vhs_glitch_timer = 0.0

items_count = {'pickles':0, 'canned':0, 'harvest':0, 'water':0, 'cigs':1, 'kerosene':0, 'wood':1, 'radio_part':0}
ITEM_NAMES_RU = {'pickles':'Маринованные огурчики','canned':'Консервы','harvest':'Урожай (овощи)','water':'Бутылка воды','cigs':'Пачка сигарет','kerosene':'Канистра керосина','wood':'Полено (дрова)','radio_part':'Деталь для радио'}
hotbar_keys = ['canned', 'water', 'cigs', 'pickles']

event_msg = Text(text='', origin=(1, 0), position=(0.82, 0.34), scale=0.95, color=color.hex('#ff6b6b'), parent=camera.ui, z=-15)
screamer_ui = Entity(parent=camera.ui, model='quad', scale=(2, 2), color=color.red, z=-20, enabled=False)
game_over_bg = Entity(parent=camera.ui, model='quad', scale=(2, 2), color=color.black, z=-21, enabled=False)
game_over_text = Text(text='GAME OVER', origin=(0,0), position=(0,0), scale=5, color=color.red, parent=camera.ui, z=-22, enabled=False)

fps_text = Text(text='FPS: 0', origin=(1, 0.5), position=(0.86, 0.48), scale=0.85, color=color.hex('#00e6d2'), parent=camera.ui, z=-16, enabled=False)

def show_message(msg, col=color.hex('#00e6d2')):
    event_msg.text = msg; event_msg.color = col; invoke(setattr, event_msg, 'text', '', delay=4.5)

# Стартовая заставка HardCode DV (убирается по SPACE или через 3.5 сек)
splash_bg = Entity(parent=camera.ui, model='quad', scale=(2.1, 2.1), color=color.hex('#090710'), z=-25)
splash_logo = Text(text='HardCode DV', origin=(0, 0), y=0.06, scale=3.2, color=color.hex('#aa50ff'), parent=camera.ui, z=-26)
splash_sub = Text(text='представляет: LastTrain   |   Нажмите [SPACE], чтобы продолжить', origin=(0, 0), y=-0.08, scale=1.0, color=color.hex('#00e6d2'), parent=camera.ui, z=-26)

def hide_splash():
    global splash_active, menu_active
    if not splash_active: return
    splash_active = False
    destroy(splash_bg); destroy(splash_logo); destroy(splash_sub)
    menu_active = True
    _set_menu_visible(True)
    play_sound(sfx_wind)

invoke(hide_splash, delay=3.5)

# Процедурная страшная фоновая картинка для меню
def _create_horror_menu_bg():
    try:
        from PIL import Image, ImageDraw, ImageFilter
        w, h = 640, 360
        img = Image.new('RGB', (w, h), (6, 7, 12))
        draw = ImageDraw.Draw(img)

        for y in range(h):
            t = y / float(h)
            r = int(7 + 28 * (t ** 2.2) if y < int(h * 0.65) else 10 + 12 * (1 - t))
            g = int(8 + 10 * (t ** 2.0))
            b = int(16 + 14 * (1 - abs(t - 0.45)))
            draw.line([(0, y), (w, y)], fill=(min(255, r), min(255, g), min(255, b)))

        mx, my = int(w * 0.24), int(h * 0.24)
        for rad, col in [(62, (45, 16, 22)), (42, (80, 26, 32)), (26, (150, 55, 55))]:
            draw.ellipse([mx - rad, my - rad, mx + rad, my + rad], fill=col)

        rng = random.Random(666)
        for _ in range(95):
            tx = rng.randint(0, w)
            th = rng.randint(60, 175)
            tw = rng.randint(14, 34)
            base_y = int(h * 0.70)
            draw.polygon([(tx, base_y - th), (tx - tw, base_y), (tx + tw, base_y)], fill=(4, 5, 8))

        draw.rectangle([0, int(h * 0.68), w, h], fill=(5, 5, 8))
        vx, vy = int(w * 0.34), int(h * 0.68)
        draw.line([(vx - 6, vy), (int(w * 0.05), h)], fill=(28, 30, 38), width=3)
        draw.line([(vx + 6, vy), (int(w * 0.56), h)], fill=(28, 30, 38), width=3)
        for i in range(1, 16):
            p = (i / 16.0) ** 1.7
            ry = int(vy + (h - vy) * p)
            lx = int((vx - 6) + (w * 0.05 - (vx - 6)) * p)
            rx = int((vx + 6) + (w * 0.56 - (vx + 6)) * p)
            draw.line([(lx - 10, ry), (rx + 10, ry)], fill=(18, 16, 20), width=max(1, int(4 * p)))

        sx, sy = int(w * 0.27), int(h * 0.54)
        draw.rectangle([sx - 15, sy, sx + 15, sy + 95], fill=(2, 2, 4))
        draw.ellipse([sx - 11, sy - 22, sx + 11, sy + 4], fill=(2, 2, 4))

        img = img.filter(ImageFilter.GaussianBlur(radius=1.1))
        draw = ImageDraw.Draw(img)
        draw.ellipse([sx - 7, sy - 11, sx - 2, sy - 7], fill=(255, 25, 25))
        draw.ellipse([sx + 2, sy - 11, sx + 7, sy - 7], fill=(255, 25, 25))

        px = img.load()
        for y in range(h):
            for x in range(w):
                dx = (x - w * 0.5) / (w * 0.5)
                dy = (y - h * 0.5) / (h * 0.5)
                vig = max(0.15, 1.0 - 0.68 * (dx * dx + dy * dy))
                noise = rng.randint(-10, 10)
                r0, g0, b0 = px[x, y]
                px[x, y] = (
                    max(0, min(255, int(r0 * vig) + noise)),
                    max(0, min(255, int(g0 * vig) + noise)),
                    max(0, min(255, int(b0 * vig) + noise)),
                )
        return Texture(img)
    except Exception:
        return None

menu_bg_tex = _create_horror_menu_bg()
menu_bg = Entity(
    parent=camera.ui,
    model='quad',
    texture=menu_bg_tex,
    scale=(2.0, 1.15) if menu_bg_tex else (2.0, 2.0),
    color=color.white if menu_bg_tex else color.hex('#0b070c'),
    z=-10,
    enabled=False,
)
menu_title = Text(
    text='LAST TRAIN',
    parent=camera.ui,
    position=(-0.78, 0.34),
    origin=(-0.5, 0),
    scale=3.2,
    color=color.hex('#d63031'),
    z=-11,
    enabled=False,
)
menu_subtitle = Text(
    text='18:00. Поезд ушёл. Остался только лес...',
    parent=camera.ui,
    position=(-0.78, 0.24),
    origin=(-0.5, 0),
    scale=0.95,
    color=color.hex('#b2bec3'),
    z=-11,
    enabled=False,
)
menu_company = Text(
    text='HardCode DV',
    parent=camera.ui,
    position=(0.86, -0.45),
    origin=(1, -1),
    scale=1.25,
    color=color.hex('#aa50ff'),
    z=-11,
    enabled=False,
)

# ============================================================
# 3. НЕБО, ЛУНА, ТУМАН И 3D-ЛАНДШАФТ
# ============================================================
sky_dome = Sky(color=color.hex('#364354'))
window.color = color.hex('#364354'); scene.fog_color = color.hex('#445264'); scene.fog_density = 0.018
ambient_light = AmbientLight(color=rgba255(165, 175, 195, 255))
sun_light = DirectionalLight(color=rgba255(210, 215, 225, 255), shadows=False); sun_light.look_at(Vec3(1, -2, -1))

blood_moon_halo = Entity(model='sphere', position=(-110, 75, -380), scale=42, color=rgba255(165, 50, 50, 60), unlit=True)
blood_moon = Entity(model='sphere', position=(-110, 75, -380), scale=19, color=color.hex('#c24848'), unlit=True)

# Звёзды на небе
stars_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
rng_stars = random.Random(777)
for _ in range(140):
    stx = rng_stars.uniform(-350, 350)
    sty = rng_stars.uniform(70, 180)
    stz = rng_stars.uniform(-450, 120)
    add_box_to_mesh(stars_mesh, stx, sty, stz, 0.7, 0.7, 0.7)
stars_mesh.generate()
stars_ent = Entity(model=stars_mesh, color=rgba255(220, 230, 255, 180), unlit=True)

ground = Entity(
    model='cube', position=(0, -0.5, -200), scale=(700, 1, 1000),
    color=color.white if tex_ground else color.hex('#4a5e3a'),
    texture=tex_ground or 'grass', texture_scale=(140, 200), collider='box'
)

def _smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)

def terrain_height(x, z):
    # Плоские зоны: станция, трасса, АЗС, склад, хижина, тропинка к хижине
    flat = 1.0
    if -58 < x < 58 and -30 < z < 28:
        flat = min(flat, _smoothstep(20.0, 46.0, max(abs(x) - 18.0, abs(z) - 8.0)))
    if -30 < x < 30 and -378 < z < 16:
        flat = min(flat, _smoothstep(10.0, 28.0, abs(x)))
    if -6 < x < 82 and -408 < z < -318:
        flat = min(flat, _smoothstep(12.0, 30.0, max(abs(x - 35.0) - 25.0, abs(z + 362.0) - 22.0)))
    if -110 < x < -50 and -280 < z < -220:
        flat = min(flat, _smoothstep(12.0, 30.0, max(abs(x + 80.0) - 14.0, abs(z + 250.0) - 14.0)))
    if -262 <= z <= -194:
        progress = (z + 200.0) / -50.0
        if 0.0 <= progress <= 1.0:
            x_curve = math.sin(progress * math.pi) * -40.0 + progress * -40.0
            flat = min(flat, _smoothstep(4.5, 18.0, abs(x - x_curve)))

    # Мягкие реалистичные холмы (меньше по высоте, без резких пиков)
    hills = (
        math.sin(x * 0.024) * math.cos(z * 0.022) * 2.6
        + math.sin(x * 0.055 + 1.2) * math.sin(z * 0.048 - 0.8) * 1.15
        + math.cos((x - z) * 0.017) * 1.4
    )
    hills = max(0.0, hills + 0.9)

    # Невысокие лесные возвышенности по краям карты
    rim_x = _smoothstep(155.0, 275.0, abs(x)) * 7.5
    rim_z = _smoothstep(395.0, 475.0, -z) * 8.0 if z < -380 else (_smoothstep(28.0, 90.0, z) * 6.5 if z > 20 else 0.0)
    return (hills + rim_x + rim_z) * flat

def _build_terrain():
    t_mesh = Mesh(vertices=[], triangles=[], normals=[], colors=[], mode='triangle')
    xs = list(range(-270, 271, 10))
    zs = list(range(-450, 71, 10))
    cols = len(xs)
    rows = len(zs)
    heights = [[terrain_height(xs[ix], zs[iz]) for ix in range(cols)] for iz in range(rows)]
    for iz in range(rows):
        for ix in range(cols):
            h = heights[iz][ix]
            # Плоские зоны чуть ниже y=0 (под основной землёй), чтобы не было щелей и артефактов
            y_pos = h - 0.06 if h > 0.02 else -0.15
            t_mesh.vertices.append(Vec3(xs[ix], y_pos, zs[iz]))
            h_l = heights[iz][max(0, ix - 1)]
            h_r = heights[iz][min(cols - 1, ix + 1)]
            h_d = heights[max(0, iz - 1)][ix]
            h_u = heights[min(rows - 1, iz + 1)][ix]
            nx = (h_l - h_r) / 20.0
            nz = (h_d - h_u) / 20.0
            t_mesh.normals.append(Vec3(nx, 1.0, nz).normalized())

            if h < 1.2:
                c = Color(0.24, 0.31, 0.19, 1.0)
            elif h < 4.5:
                k = (h - 1.2) / 3.3
                c = Color(0.24 + 0.07*k, 0.31 - 0.03*k, 0.19 + 0.02*k, 1.0)
            else:
                k = min(1.0, (h - 4.5) / 8.0)
                c = Color(0.31 + 0.08*k, 0.28 + 0.05*k, 0.21 + 0.07*k, 1.0)
            t_mesh.colors.append(c)

    for iz in range(rows - 1):
        for ix in range(cols - 1):
            i0 = iz * cols + ix
            i1 = i0 + 1
            i2 = i0 + cols
            i3 = i2 + 1
            if max(heights[iz][ix], heights[iz][ix+1], heights[iz+1][ix], heights[iz+1][ix+1]) > 0.01:
                t_mesh.triangles.extend([(i0, i1, i3), (i0, i3, i2)])
    t_mesh.generate()
    return t_mesh

terrain_entity = Entity(model=_build_terrain(), texture=tex_ground, texture_scale=(30, 30))
camera.clip_plane_far = 500

# Валуны и камни на ландшафте
rocks_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
rng_rocks = random.Random(303)
for _ in range(180):
    rx = rng_rocks.uniform(-220, 220)
    rz = rng_rocks.uniform(-420, 40)
    if -14 < rx < 14 and -370 < rz < 12: continue
    ry = terrain_height(rx, rz)
    rsx = rng_rocks.uniform(0.9, 2.8)
    rsy = rng_rocks.uniform(0.6, 1.8)
    rsz = rng_rocks.uniform(0.9, 2.6)
    add_box_to_mesh(rocks_mesh, rx, ry + rsy * 0.35, rz, rsx, rsy, rsz)
rocks_mesh.generate()
Entity(model=rocks_mesh, color=color.hex('#595b61'), texture=tex_brick)

# ============================================================
# 4. КАРТА И УЛУЧШЕННАЯ ЗАБРОШЕННАЯ СТАНЦИЯ
# ============================================================
platform = Entity(model='cube', position=(0, 0.25, 0), scale=(56, 0.5, 16), color=color.hex('#6b6b70'), texture=tex_brick or 'brick', texture_scale=(10, 3), collider='box')
# Бордюр вдоль путей и ступеньки к дороге
Entity(model='cube', position=(0, 0.52, 7.6), scale=(56, 0.12, 0.5), color=color.hex('#8a8882'))
Entity(model='cube', position=(0, 0.16, -8.3), scale=(14, 0.32, 0.8), color=color.hex('#5d5e63'), collider='box')
Entity(model='cube', position=(0, 0.06, 6.9), scale=(360, 0.12, 0.18), color=color.hex('#3b3e47'))
Entity(model='cube', position=(0, 0.06, 9.1), scale=(360, 0.12, 0.18), color=color.hex('#3b3e47'))
sleepers_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
for sx_tie in range(-160, 161, 2):
    add_box_to_mesh(sleepers_mesh, sx_tie, 0.03, 8.0, 0.35, 0.06, 3.0)
sleepers_mesh.generate()
Entity(model=sleepers_mesh, color=color.hex('#382a22'))

# Детализированный поезд
train = Entity(position=(0, 0.2, 8.0))
for idx_car, (cx_car, col_car) in enumerate([(15, '#1c303d'), (-10, '#273b36'), (-35, '#273b36')]):
    w_car = 20 if idx_car == 0 else 22
    Entity(parent=train, model='cube', position=(cx_car, 1.55, 0), scale=(w_car, 3.0, 2.8), color=color.hex(col_car), texture=tex_metal)
    Entity(parent=train, model='cube', position=(cx_car, 3.12, 0), scale=(w_car-0.4, 0.2, 2.4), color=color.hex('#22262b'))
    for wx in range(-w_car//2 + 2, w_car//2 - 1, 3):
        Entity(parent=train, model='cube', position=(cx_car + wx, 1.85, -1.42), scale=(1.2, 0.8, 0.05), color=color.hex('#0d131a'))

# Фонарные столбы и лавочки на перроне
for lx_pole in [-22, -4, 8, 22]:
    Entity(model='cylinder', position=(lx_pole, 2.4, 5.2), scale=(0.14, 3.8, 0.14), color=color.hex('#443832'), texture=tex_rust, collider='box')
    Entity(model='cube', position=(lx_pole, 4.35, 5.5), scale=(0.25, 0.18, 0.8), color=color.hex('#3a3e44'))
station_lamp = PointLight(position=(-4, 4.0, 5.5), color=rgba255(255, 195, 120, 255))
Entity(model='cube', position=(-4, 4.25, 5.8), scale=(0.22, 0.14, 0.22), color=rgba255(255, 210, 140, 255), unlit=True)

# Покосившаяся лавочка и табличка станции
Entity(model='cube', position=(5.5, 0.72, 3.8), scale=(2.4, 0.1, 0.65), rotation=(0, 4, 2), color=color.hex('#5e412b'), texture=tex_wood, collider='box')
Entity(model='cube', position=(4.5, 0.58, 3.8), scale=(0.12, 0.35, 0.55), color=color.hex('#2e2e33'))
Entity(model='cube', position=(6.5, 0.58, 3.8), scale=(0.12, 0.35, 0.55), color=color.hex('#2e2e33'))
Entity(model='cube', position=(-2.0, 1.7, 4.5), scale=(0.1, 2.4, 0.1), color=color.hex('#4b3a30'))
Entity(model='cube', position=(0.4, 1.7, 4.5), scale=(0.1, 2.4, 0.1), color=color.hex('#4b3a30'))
Entity(model='cube', position=(-0.8, 2.55, 4.5), scale=(2.8, 0.65, 0.08), rotation=(0, 0, -4), color=color.hex('#787266'), texture=tex_rust)

# Заброшенное здание станции (X=-15, Z=-4, вход со стороны перрона +Z)
st_pos = Vec3(-15, 0.5, -4)
Entity(model='cube', position=(st_pos.x, st_pos.y + 0.05, st_pos.z), scale=(12, 0.1, 8), color=color.hex('#4d4944'), texture=tex_brick, texture_scale=(4, 3), collider='box')
Entity(model='cube', position=(st_pos.x, st_pos.y + 2.1, st_pos.z - 3.85), scale=(12, 4.2, 0.3), color=color.hex('#787672'), texture=tex_brick, texture_scale=(4, 2), collider='box')
Entity(model='cube', position=(st_pos.x - 5.85, st_pos.y + 2.1, st_pos.z), scale=(0.3, 4.2, 8), color=color.hex('#73706b'), texture=tex_brick, texture_scale=(3, 2), collider='box')
Entity(model='cube', position=(st_pos.x + 5.85, st_pos.y + 2.1, st_pos.z), scale=(0.3, 4.2, 8), color=color.hex('#73706b'), texture=tex_brick, texture_scale=(3, 2), collider='box')
# Фасад с дверным проёмом и выбитыми окнами
Entity(model='cube', position=(st_pos.x - 3.6, st_pos.y + 2.1, st_pos.z + 3.85), scale=(4.8, 4.2, 0.3), color=color.hex('#7a7772'), texture=tex_brick, collider='box')
Entity(model='cube', position=(st_pos.x + 3.6, st_pos.y + 2.1, st_pos.z + 3.85), scale=(4.8, 4.2, 0.3), color=color.hex('#7a7772'), texture=tex_brick, collider='box')
Entity(model='cube', position=(st_pos.x, st_pos.y + 3.55, st_pos.z + 3.85), scale=(2.4, 1.3, 0.3), color=color.hex('#7a7772'), texture=tex_brick, collider='box')
# Прогнившая покосившаяся крыша с дырой и трубой
Entity(model='cube', position=(st_pos.x - 1.4, st_pos.y + 4.35, st_pos.z), scale=(9.6, 0.28, 8.8), rotation=(0, 0, 4), color=color.hex('#3d2c22'), texture=tex_rust, collider='box')
Entity(model='cube', position=(st_pos.x + 4.4, st_pos.y + 4.2, st_pos.z - 1.2), scale=(3.8, 0.25, 6.2), rotation=(0, 0, -5), color=color.hex('#35261d'), texture=tex_rust, collider='box')
Entity(model='cube', position=(st_pos.x - 3.5, st_pos.y + 5.0, st_pos.z - 2.0), scale=(0.9, 1.6, 0.9), color=color.hex('#5a4e4a'), texture=tex_brick)
# Покосившаяся открытая дверь и заколоченные доски на окнах
Entity(model='cube', position=(st_pos.x - 1.15, st_pos.y + 1.35, st_pos.z + 4.5), scale=(1.5, 2.7, 0.12), rotation=(0, 65, 5), color=color.hex('#4e3624'), texture=tex_wood, collider='box')
for wx_off in [-3.6, 3.6]:
    Entity(model='cube', position=(st_pos.x + wx_off, st_pos.y + 2.1, st_pos.z + 4.02), scale=(2.2, 1.4, 0.08), color=color.hex('#0d0f14'))
    Entity(model='cube', position=(st_pos.x + wx_off, st_pos.y + 2.25, st_pos.z + 4.09), scale=(2.5, 0.18, 0.06), rotation=(0, 0, 12), color=color.hex('#634329'), texture=tex_wood)
    Entity(model='cube', position=(st_pos.x + wx_off, st_pos.y + 1.85, st_pos.z + 4.09), scale=(2.5, 0.18, 0.06), rotation=(0, 0, -9), color=color.hex('#593b23'), texture=tex_wood)
# Внутри заброшенного здания: старая касса и обломки
Entity(model='cube', position=(st_pos.x + 3.2, st_pos.y + 0.55, st_pos.z - 2.2), scale=(3.4, 1.1, 1.0), color=color.hex('#4d3523'), texture=tex_wood, collider='box')
Entity(model='cube', position=(st_pos.x - 3.0, st_pos.y + 0.18, st_pos.z + 0.6), scale=(2.2, 0.12, 0.5), rotation=(0, 28, 6), color=color.hex('#5c402a'), texture=tex_wood)
Entity(model='cube', position=(st_pos.x - 1.5, st_pos.y + 0.12, st_pos.z - 1.0), scale=(1.8, 0.1, 0.35), rotation=(0, -35, 0), color=color.hex('#4f3622'), texture=tex_wood)

kiosk_pos = Vec3(15, 0, -3)
Entity(model='cube', position=(kiosk_pos.x, 1.5, kiosk_pos.z), scale=(4, 3, 4), color=color.hex('#6e482b'), texture=tex_wood or 'wood', texture_scale=(2,2), collider='box')
Entity(model='cube', position=(kiosk_pos.x, 3.1, kiosk_pos.z), scale=(4.5, 0.2, 4.5), color=color.hex('#3a2210'), collider='box')
Entity(model='cube', position=(kiosk_pos.x, 1.8, kiosk_pos.z-2.01), scale=(2, 1.2, 0.1), color=color.black)

# Асфальтовая дорога (до АЗС и далее)
Entity(model='cube', position=(0, 0.05, -185), scale=(14, 0.1, 360), color=color.white if tex_asphalt else color.hex('#333338'), texture=tex_asphalt or 'brick', texture_scale=(7, 180), collider='box')
road_dashes_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
for z_dash in range(-12, -355, -15):
    add_box_to_mesh(road_dashes_mesh, 0, 0.11, z_dash, 0.3, 0.02, 6.0)
road_dashes_mesh.generate()
Entity(model=road_dashes_mesh, color=color.hex('#dcdde0'))

poles_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
for pz in range(-25, -355, -45):
    add_box_to_mesh(poles_mesh, 9.0, 3.2, pz, 0.22, 6.4, 0.22)
    add_box_to_mesh(poles_mesh, 9.0, 6.1, pz, 1.6, 0.14, 0.14)
poles_mesh.generate()
Entity(model=poles_mesh, color=color.hex('#4a382b'), texture=tex_wood)

# АЗС (Z=-350)
azs_pos = Vec3(20, 0, -350)
Entity(model='cube', position=(azs_pos.x, 0.1, azs_pos.z), scale=(24, 0.2, 16), color=color.hex('#525258'), texture=tex_brick or 'brick', texture_scale=(4, 4), collider='box')
Entity(model='cube', position=(azs_pos.x, 6.0, azs_pos.z), scale=(24, 0.4, 16), color=color.hex('#7a3232'), texture=tex_brick or 'brick', texture_scale=(4, 4), collider='box')
for cx in [-10, 10]:
    for cz in [-7, 7]:
        Entity(model='cube', position=(azs_pos.x+cx, 3.0, azs_pos.z+cz), scale=(0.6, 6.0, 0.6), color=color.hex('#525259'), collider='box')

shop_pos = Vec3(azs_pos.x + 16, 0, azs_pos.z)
Entity(model='cube', position=(shop_pos.x, 0.1, shop_pos.z), scale=(10, 0.2, 12), color=color.hex('#525258'), texture=tex_brick or 'brick', texture_scale=(3, 3), collider='box')
Entity(model='cube', position=(shop_pos.x, 4.0, shop_pos.z), scale=(10.4, 0.3, 12.4), color=color.hex('#3a3a3f'), collider='box')
Entity(model='cube', position=(shop_pos.x+4.85, 2.0, shop_pos.z), scale=(0.3, 4.0, 12), color=color.hex('#5a5a5f'), collider='box')
Entity(model='cube', position=(shop_pos.x, 2.0, shop_pos.z-5.85), scale=(10, 4.0, 0.3), color=color.hex('#5a5a5f'), collider='box')
Entity(model='cube', position=(shop_pos.x, 2.0, shop_pos.z+5.85), scale=(10, 4.0, 0.3), color=color.hex('#5a5a5f'), collider='box')
azs_light = PointLight(position=(azs_pos.x, 5.2, azs_pos.z), color=rgba255(255, 240, 200, 255)); azs_light.enabled = False
shop_light = PointLight(position=(shop_pos.x, 3.3, shop_pos.z), color=rgba255(220, 240, 255, 255)); shop_light.enabled = False

gen_obj = Entity(name='generator', position=(shop_pos.x, 0, shop_pos.z+7), collider='box')
Entity(parent=gen_obj, model='cube', position=(0, 0.8, 0), scale=(1.6, 1.3, 1.0), color=color.hex('#2e523a'))
Entity(parent=gen_obj, model='cylinder', position=(0.6, 1.5, 0), scale=(0.2, 0.8, 0.2), color=color.gray, rotation=(90, 0, 0))
diesel_can = Entity(name='diesel_can', model='cube', position=(shop_pos.x+6.0, 0.5, shop_pos.z-4.0), scale=(0.45, 0.7, 0.35), color=color.hex('#d63031'), collider='box')
flashlight_pickup = Entity(name='flashlight_pickup', model='cylinder', position=(shop_pos.x+2.0, 1.15, shop_pos.z-1.2), scale=(0.15, 0.55, 0.15), rotation=(90, 0, 0), color=color.hex('#f1c40f'), collider='box')

wh_pos = Vec3(55, 0, -380)
Entity(model='cube', position=(wh_pos.x, 0.1, wh_pos.z), scale=(16, 0.2, 14), color=color.hex('#4a4a4a'), texture=tex_brick or 'brick', texture_scale=(3, 3), collider='box')
Entity(model='cube', position=(wh_pos.x, 4.5, wh_pos.z), scale=(16.4, 0.3, 14.4), color=color.hex('#3a3a3a'), collider='box')
Entity(model='cube', position=(wh_pos.x-7.85, 2.25, wh_pos.z), scale=(0.3, 4.5, 14), color=color.hex('#4a3a2d'), collider='box')
Entity(model='cube', position=(wh_pos.x, 2.25, wh_pos.z-6.85), scale=(16, 4.5, 0.3), color=color.hex('#4a3a2d'), collider='box')
Entity(model='cube', position=(wh_pos.x, 2.25, wh_pos.z+6.85), scale=(16, 4.5, 0.3), color=color.hex('#4a3a2d'), collider='box')

# Хижина (X=-80, Z=-250)
cabin_pos = Vec3(-80, 0, -250)
Entity(model='cube', position=(cabin_pos.x, 0.1, cabin_pos.z), scale=(10, 0.2, 10), color=color.hex('#6b4830'), texture=tex_wood or 'wood', texture_scale=(4, 4), collider='box')
Entity(model='cube', position=(cabin_pos.x, 4.0, cabin_pos.z), scale=(10.6, 0.3, 10.6), color=color.hex('#3a2519'), collider='box')
Entity(model='cube', position=(cabin_pos.x, 2.0, cabin_pos.z-4.85), scale=(10, 4.0, 0.3), color=color.hex('#6b4a35'), collider='box')
Entity(model='cube', position=(cabin_pos.x-4.85, 2.0, cabin_pos.z), scale=(0.3, 4.0, 10), color=color.hex('#6b4a35'), collider='box')
Entity(model='cube', position=(cabin_pos.x+4.85, 2.0, cabin_pos.z), scale=(0.3, 4.0, 10), color=color.hex('#6b4a35'), collider='box')
Entity(model='cube', position=(cabin_pos.x-3.0, 2.0, cabin_pos.z+4.85), scale=(4.0, 4.0, 0.3), color=color.hex('#6b4a35'), collider='box')
Entity(model='cube', position=(cabin_pos.x+3.0, 2.0, cabin_pos.z+4.85), scale=(4.0, 4.0, 0.3), color=color.hex('#6b4a35'), collider='box')
Entity(model='cube', position=(cabin_pos.x, 3.5, cabin_pos.z+4.85), scale=(2.0, 1.0, 0.3), color=color.hex('#6b4a35'), collider='box')
cabin_door = Entity(name='cabin_door', model='cube', position=(cabin_pos.x-1.0, 1.35, cabin_pos.z+4.85), scale=(2.0, 2.7, 0.15), color=color.hex('#8b5a38'), collider='box')

path_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
for z_step in range(-200, -250, -2):
    progress = (z_step + 200) / -50.0
    x_curve = math.sin(progress * math.pi) * -40 + progress * -40 
    w = 1.2
    v_idx = len(path_mesh.vertices)
    path_mesh.vertices.extend([Vec3(x_curve-w, 0.03, z_step-1), Vec3(x_curve+w, 0.03, z_step-1), Vec3(x_curve+w, 0.03, z_step+1), Vec3(x_curve-w, 0.03, z_step+1)])
    path_mesh.normals.extend([Vec3(0,1,0)]*4)
    path_mesh.triangles.extend([(v_idx, v_idx+1, v_idx+2), (v_idx, v_idx+2, v_idx+3)])
path_mesh.generate()
Entity(model=path_mesh, color=color.hex('#5a4a3a'))

stove = Entity(name='stove', model='cube', position=(cabin_pos.x-3.5, 0.9, cabin_pos.z-3.5), scale=(1.4, 1.8, 1.4), color=color.hex('#3b3b3b'), collider='box')
stove_light = PointLight(position=(cabin_pos.x-3.5, 2.0, cabin_pos.z-3.5), color=rgba255(255, 125, 45, 255)); stove_light.enabled = False
table_ent = Entity(position=(cabin_pos.x+3.0, 0, cabin_pos.z-3.0), collider='box')
Entity(parent=table_ent, model='cube', position=(0, 0.8, 0), scale=(2.4, 0.1, 1.6), color=color.hex('#7a5436'))
Entity(parent=table_ent, model='cube', position=(-1.0, 0.4, -0.6), scale=(0.1, 0.8, 0.1), color=color.hex('#5a3a1a'))
Entity(parent=table_ent, model='cube', position=(1.0, 0.4, -0.6), scale=(0.1, 0.8, 0.1), color=color.hex('#5a3a1a'))
kerosene_lamp = Entity(name='kerosene_lamp', model='sphere', position=(cabin_pos.x+2.5, 1.0, cabin_pos.z-3.0), scale=(0.3, 0.4, 0.3), color=color.hex('#e67e22'), collider='box')
lamp_light = PointLight(position=(cabin_pos.x+2.5, 1.5, cabin_pos.z-3.0), color=rgba255(255, 190, 120, 255)); lamp_light.enabled = False
military_radio = Entity(name='military_radio', model='cube', position=(cabin_pos.x+3.5, 0.95, cabin_pos.z-3.0), scale=(0.7, 0.3, 0.5), color=color.hex('#2d5a27'), collider='box')

well_obj = Entity(name='water_well', position=(cabin_pos.x-7.0, 0, cabin_pos.z+2.0))
Entity(parent=well_obj, model='cylinder', position=(0, 0.6, 0), scale=(1.6, 1.2, 1.6), color=color.hex('#77777f'), collider='box')
Entity(parent=well_obj, model='cube', position=(-0.7, 1.8, 0), scale=(0.1, 1.2, 0.1), color=color.hex('#3b281c'))
Entity(parent=well_obj, model='cube', position=(0.7, 1.8, 0), scale=(0.1, 1.2, 0.1), color=color.hex('#3b281c'))
Entity(parent=well_obj, model='cube', position=(0, 2.4, 0), scale=(1.8, 0.1, 1.0), color=color.hex('#3b281c'))

base_y = -4.2
Entity(model='cube', position=(cabin_pos.x, base_y, cabin_pos.z), scale=(10, 0.2, 10), color=color.hex('#444448'), texture=tex_brick or 'brick', texture_scale=(4, 4), collider='box')
Entity(model='cube', position=(cabin_pos.x, base_y+2.0, cabin_pos.z-4.85), scale=(10, 4.0, 0.3), color=color.hex('#4a4a4a'), collider='box')
Entity(model='cube', position=(cabin_pos.x, base_y+2.0, cabin_pos.z+4.85), scale=(10, 4.0, 0.3), color=color.hex('#4a4a4a'), collider='box')
Entity(model='cube', position=(cabin_pos.x-4.85, base_y+2.0, cabin_pos.z), scale=(0.3, 4.0, 10), color=color.hex('#4a4a4a'), collider='box')
Entity(model='cube', position=(cabin_pos.x+4.85, base_y+2.0, cabin_pos.z), scale=(0.3, 4.0, 10), color=color.hex('#4a4a4a'), collider='box')
for step in range(10):
    Entity(model='cube', position=(cabin_pos.x+3.0, -0.3-step*0.4, cabin_pos.z+1.0+step*0.35), scale=(2.0, 0.3, 0.6), color=color.hex('#6b4429'), collider='box')
shelf_ent = Entity(position=(cabin_pos.x-3.0, base_y, cabin_pos.z-3.0), collider='box')
Entity(parent=shelf_ent, model='cube', position=(0, 0.8, 0), scale=(2.4, 0.1, 1.0), color=color.hex('#4a3525'))
Entity(parent=shelf_ent, model='cube', position=(0, 1.6, 0), scale=(2.4, 0.1, 1.0), color=color.hex('#4a3525'))
shotgun_pickup = Entity(name='shotgun_pickup', model='cube', position=(cabin_pos.x-3.0, base_y+1.7, cabin_pos.z-3.0), scale=(1.0, 0.1, 0.1), rotation=(0, 20, 0), color=color.hex('#1a1a1f'), collider='box')
ammo_box_20 = Entity(name='ammo_box_20', model='cube', position=(cabin_pos.x-2.0, base_y+1.7, cabin_pos.z-3.0), scale=(0.4, 0.2, 0.3), color=color.hex('#b33939'), collider='box')

# ============================================================
# ГУСТОЙ ЛЕС (1800 ДЕРЕВЬЕВ НА РЕЛЬЕФЕ)
# ============================================================
trunks_mesh = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
crowns_mesh_a = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
crowns_mesh_b = Mesh(vertices=[], triangles=[], normals=[], mode='triangle')
random.seed(2024)
for i_tree in range(1400):
    tx, tz = random.uniform(-220, 220), random.uniform(-425, 45)
    if (-22 <= tx <= 22 and -405 <= tz <= 16): continue
    if (-12 <= tx <= 82 and -405 <= tz <= -318): continue
    if (-105 <= tx <= -55 and -275 <= tz <= -225): continue
    if (-85 <= tx <= 8 and -262 <= tz <= -188): continue
    if (-34 <= tx <= 34 and -15 <= tz <= 16): continue

    ty = terrain_height(tx, tz)
    sh = random.uniform(0.85, 1.55)
    sw = random.uniform(0.82, 1.32)
    add_box_to_mesh(trunks_mesh, tx, ty + 1.4 * sh, tz, 0.42 * sw, 2.8 * sh, 0.42 * sw)
    target_crown = crowns_mesh_a if (i_tree % 2 == 0) else crowns_mesh_b
    add_pyramid_to_mesh(target_crown, tx, ty + 2.0 * sh, tz, 3.4 * sw, 2.3 * sh)
    add_pyramid_to_mesh(target_crown, tx, ty + 3.4 * sh, tz, 2.5 * sw, 2.1 * sh)
    add_pyramid_to_mesh(target_crown, tx, ty + 4.7 * sh, tz, 1.7 * sw, 1.8 * sh)
trunks_mesh.generate(); crowns_mesh_a.generate(); crowns_mesh_b.generate()
Entity(model=trunks_mesh, color=color.hex('#473221'), texture=tex_wood)
Entity(model=crowns_mesh_a, color=color.hex('#1a3822'))
Entity(model=crowns_mesh_b, color=color.hex('#22452a'))

# ============================================================
# СПАВН РЕСУРСОВ, ЗОМБИ, ИГРОК
# ============================================================
loot_entities = []
def spawn_world_loot(is_first_day=False):
    for obj in loot_entities:
        try: destroy(obj)
        except: pass
    loot_entities.clear()
    if is_first_day:
        loot_entities.append(create_volumetric_item((cabin_pos.x-3.0, base_y+1.0, cabin_pos.z-3.0), 'pickles', color.green))
        loot_entities.append(create_volumetric_item((cabin_pos.x-3.5, base_y+1.0, cabin_pos.z-3.0), 'canned', color.orange))
        loot_entities.append(create_volumetric_item((cabin_pos.x-2.5, base_y+1.0, cabin_pos.z-3.0), 'harvest', color.red))
        loot_entities.append(create_volumetric_item((kiosk_pos.x, 0.5, kiosk_pos.z-1.5), 'water', color.blue))
        loot_entities.append(create_volumetric_item((kiosk_pos.x+0.8, 0.5, kiosk_pos.z-1.5), 'cigs', color.white))
        loot_entities.append(create_volumetric_item((st_pos.x+2.6, st_pos.y+1.25, st_pos.z-2.2), 'canned', color.orange))
        loot_entities.append(create_volumetric_item((st_pos.x-4.2, st_pos.y+0.35, st_pos.z-2.0), 'wood', color.hex('#8c5832')))

    far_spots = [
        (wh_pos.x-2.5, 1.65, wh_pos.z-2.5, 'kerosene', color.hex('#f39c12'), 0.85),
        (wh_pos.x-2.5, 1.65, wh_pos.z-1.2, 'canned', color.hex('#e67e22'), 0.65),
        (shop_pos.x-2.0, 0.4, shop_pos.z+2.5, 'cigs', color.hex('#ecf0f1'), 0.60),
        (-28, terrain_height(-28, -35)+0.3, -35, 'wood', color.hex('#8c5832'), 0.55),
        (34, terrain_height(34, -42)+0.3, -42, 'wood', color.hex('#8c5832'), 0.55),
        (-42, terrain_height(-42, -72)+0.3, -72, 'radio_part', color.hex('#00cec9'), 0.50),
        (40, terrain_height(40, -88)+0.3, -88, 'radio_part', color.hex('#00cec9'), 0.50),
    ]
    for x, y, z, kind, col, chance in far_spots:
        if is_first_day or random.random() < chance:
            loot_entities.append(create_volumetric_item((x, y, z), kind, col))
spawn_world_loot(is_first_day=True)

zombies = []; spawn_timer = 0.0
def spawn_zombie():
    angle = random.uniform(0, 6.28); dist = random.uniform(26, 38)
    zx, zz = player.x + math.cos(angle) * dist, player.z + math.sin(angle) * dist
    z_ent = Entity(name='zombie', model='cube', position=(zx, terrain_height(zx, zz) + 1.1, zz), scale=(0.8, 2.1, 0.8), color=color.hex('#2c3e2e'), collider='box')
    Entity(parent=z_ent, model='sphere', position=(-0.18, 0.35, 0.42), scale=(0.12, 0.08, 0.1), color=color.red, unlit=True)
    Entity(parent=z_ent, model='sphere', position=(0.18, 0.35, 0.42), scale=(0.12, 0.08, 0.1), color=color.red, unlit=True)
    zombies.append({'entity': z_ent, 'hp': 2})

observers = []
def spawn_observer():
    angle = random.uniform(0, 6.28); dist = random.uniform(22, 34)
    ox, oz = player.x + math.cos(angle) * dist, player.z + math.sin(angle) * dist
    body = Entity(name='observer', model='cube', position=(ox, terrain_height(ox, oz) + 1.1, oz), scale=(0.7, 2.0, 0.5), color=rgba255(8, 4, 12, 255), unlit=True)
    Entity(parent=body, model='sphere', position=(-0.15, 0.35, 0.26), scale=(0.11, 0.07, 0.07), color=rgba255(255, 20, 20, 255), unlit=True)
    Entity(parent=body, model='sphere', position=(0.15, 0.35, 0.26), scale=(0.11, 0.07, 0.07), color=rgba255(255, 20, 20, 255), unlit=True)
    observers.append({'entity': body, 'timer': 5.0}); play_sound(sfx_whisper)

player = FirstPersonController(position=(0, 1.0, 0), speed=6.5)
player.cursor.color = color.hex('#00e6d2'); player.enabled = False
mouse.locked = False

flashlight = SpotLight(parent=camera, color=rgba255(235, 250, 255, 255), rotation=(5, 0, 0)); flashlight.enabled = False
flashlight_model = Entity(parent=camera, position=(0.3, -0.2, 0.5), model='cylinder', rotation=(90, 0, 0), scale=(0.05, 0.2, 0.05), color=color.black, enabled=False)
gun_model = Entity(parent=camera, position=(0.35, -0.3, 0.7), enabled=False)
Entity(parent=gun_model, model='cube', position=(-0.05, 0, 0), scale=(0.07, 0.07, 0.9), color=color.hex('#222226'))
Entity(parent=gun_model, model='cube', position=(0.05, 0, 0), scale=(0.07, 0.07, 0.9), color=color.hex('#222226'))

# UI
hud_stats = Text(text='', position=(-0.81, 0.43), scale=0.80, color=color.white, parent=camera.ui, z=-2)
interact_hint = Text(text='', origin=(1, 0), position=(0.82, 0.27), scale=0.95, color=color.hex('#00e6d2'), parent=camera.ui, z=-2)
BAR_WIDTH = 0.22; BAR_HEIGHT = 0.024; BAR_SPACING = 0.036; BAR_X = -0.86; BAR_Y_BASE = -0.42
stat_bars = {}
def _create_stat_bar(label_text, bar_color, y_pos):
    Entity(parent=camera.ui, model='quad', position=(BAR_X, y_pos), scale=(BAR_WIDTH+0.006, BAR_HEIGHT+0.006), color=rgba255(10, 10, 15, 220), z=-3)
    fill = Entity(parent=camera.ui, model='quad', position=(BAR_X, y_pos), scale=(BAR_WIDTH, BAR_HEIGHT), color=bar_color, z=-4)
    Text(parent=camera.ui, text=label_text, position=(BAR_X-BAR_WIDTH/2-0.012, y_pos), origin=(1, 0), scale=0.58, color=color.white, z=-4)
    return {'fill': fill}

stat_bars['hunger'] = _create_stat_bar('Голод', color.hex('#b58900'), BAR_Y_BASE + 2*BAR_SPACING)
stat_bars['thirst'] = _create_stat_bar('Жажда', color.hex('#38bdf8'), BAR_Y_BASE + 1*BAR_SPACING)
stat_bars['stress'] = _create_stat_bar('Стресс', color.hex('#94a3b8'), BAR_Y_BASE)

hotbar_slots = []; hotbar_texts = []
hotbar_colors = [color.hex('#e67e22'), color.hex('#38bdf8'), color.hex('#e2e8f0'), color.hex('#2ecc71')]
for idx in range(4):
    sx = -0.18 + idx * 0.12
    hotbar_slots.append(Entity(parent=camera.ui, model='quad', position=(sx, -0.435), scale=(0.10, 0.075), color=rgba255(18, 21, 29, 220), z=-3))
    Entity(parent=camera.ui, model='quad', position=(sx, -0.402), scale=(0.085, 0.008), color=hotbar_colors[idx], z=-4)
    hotbar_texts.append(Text(parent=camera.ui, text='', position=(sx, -0.438), origin=(0, 0), scale=0.72, color=color.white, z=-4))

inv_panel = Entity(parent=camera.ui, model='quad', position=(0, 0), scale=(0.75, 0.65), color=color.hex('#0f1117'), z=-3, enabled=False)
inv_title = Text(parent=camera.ui, text='РЮКЗАК ВЫЖИВШЕГО  [I / Ш - закрыть]', position=(0, 0.26), origin=(0, 0), scale=1.1, color=color.hex('#00e6d2'), z=-4, enabled=False)
inv_body = Text(parent=camera.ui, text='', position=(-0.32, 0.18), scale=0.9, color=color.white, z=-4, enabled=False)

# Чистые мягкие полосы виньетки по краям
def _create_vignette_layer(z_pos):
    return [Entity(parent=camera.ui, model='quad', scale=(sx, sy), position=(px, py), color=rgba255(0,0,0,0), z=z_pos) for sx, sy, px, py in [(2.1, 0.16, 0, 0.46), (2.1, 0.16, 0, -0.46), (0.16, 1.2, -0.86, 0), (0.16, 1.2, 0.86, 0)]]

vignette_hp = _create_vignette_layer(1); vignette_stress = _create_vignette_layer(2)

# Тонкие и лёгкие сканлайны VHS-камеры (мелкие полоски, без затемнения экрана)
def _create_vhs_scanlines():
    try:
        from PIL import Image
        w, h = 4, 720
        img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        pixels = img.load()
        for y in range(0, h, 4):
            for x in range(w):
                pixels[x, y] = (0, 0, 0, 255)
        tex = Texture(img)
        tex.filtering = None
        return Entity(parent=camera.ui, model='quad', texture=tex, scale=(2.1, 1.15), color=rgba255(255, 255, 255, 18), z=3)
    except Exception:
        return Entity(parent=camera.ui, model='quad', scale=(2.1, 1.15), color=rgba255(0, 0, 0, 0), z=3)

vhs_scanlines = _create_vhs_scanlines()
vhs_track_bar = Entity(parent=camera.ui, model='quad', position=(0, 0.6), scale=(2.1, 0.004), color=rgba255(220, 235, 255, 16), z=3)
vhs_chroma_r = Entity(parent=camera.ui, model='quad', position=(0.01, 0), scale=(2.1, 0.006), color=rgba255(255, 40, 60, 0), z=3)
vhs_chroma_c = Entity(parent=camera.ui, model='quad', position=(-0.01, 0), scale=(2.1, 0.006), color=rgba255(40, 240, 255, 0), z=3)

# Элементы видоискателя VHS-камеры (уголки, REC, дата/время)
vhs_hud_elements = []
for cx, cy in [(-0.84, 0.45), (0.84, 0.45), (-0.84, -0.45), (0.84, -0.45)]:
    sx = -1 if cx > 0 else 1
    sy = -1 if cy > 0 else 1
    vhs_hud_elements.append(Entity(parent=camera.ui, model='quad', position=(cx + sx*0.02, cy), scale=(0.04, 0.0025), color=rgba255(255, 255, 255, 110), z=-1, enabled=False))
    vhs_hud_elements.append(Entity(parent=camera.ui, model='quad', position=(cx, cy + sy*0.02), scale=(0.0025, 0.04), color=rgba255(255, 255, 255, 110), z=-1, enabled=False))

vhs_rec_dot = Entity(parent=camera.ui, model='circle', position=(0.71, 0.42), scale=0.014, color=color.red, z=-2, enabled=False)
vhs_rec_text = Text(parent=camera.ui, text='REC  VHS-SP', position=(0.73, 0.42), origin=(-0.5, 0), scale=0.72, color=color.white, z=-2, enabled=False)
vhs_cam_time = Text(parent=camera.ui, text='OCT 25 1998  18:00', position=(0.82, -0.42), origin=(1, 0), scale=0.72, color=rgba255(235, 235, 235, 200), z=-2, enabled=False)
vhs_hud_elements.extend([vhs_rec_dot, vhs_rec_text, vhs_cam_time])

def _set_vhs_hud(visible):
    for elem in vhs_hud_elements:
        elem.enabled = visible

cigarette_model = Entity(parent=camera, position=(0.3, -0.35, 0.6), rotation=(0, 0, -15), enabled=False)
Entity(parent=cigarette_model, model='cylinder', position=(0, 0, -0.08), scale=(0.028, 0.12, 0.028), color=color.hex('#8b5a2b'), rotation=(90, 0, 0))
Entity(parent=cigarette_model, model='cylinder', position=(0, 0, -0.25), scale=(0.025, 0.22, 0.025), color=color.hex('#f0f0f0'), rotation=(90, 0, 0))
cigarette_ember = Entity(parent=cigarette_model, model='sphere', position=(0, 0, -0.38), scale=(0.04, 0.04, 0.04), color=rgba255(255, 100, 20, 255), unlit=True)

smoke_particles = []
def spawn_smoke_puff():
    try: wp = cigarette_ember.world_position
    except: return
    p = Entity(model='sphere', position=wp, scale=0.05, color=rgba255(220, 220, 220, 160), unlit=True)
    smoke_particles.append({'entity': p, 'age': 0.0, 'life': 1.5, 'vel': Vec3(random.uniform(-0.15, 0.15), random.uniform(0.3, 0.55), random.uniform(-0.15, 0.15))})

def refresh_ui_boxes():
    for idx, k in enumerate(hotbar_keys):
        hotbar_texts[idx].text = f'[{idx+1}]  {items_count[k]}'
    if inv_open:
        lines = [f'• {ru}: {items_count[k]} шт.' for k, ru in ITEM_NAMES_RU.items()]
        lines.extend(['', f'• Двустволка: {"Есть" if has_shotgun else "Нет"}', f'• Фонарик: {"Есть [F]" if has_flashlight else "Нет"}'])
        inv_body.text = '\n'.join(lines)

def use_consumable(kind):
    global hunger, thirst, stress, hp
    if items_count[kind] == 0: return show_message(f'Нет: {ITEM_NAMES_RU[kind]}!', color.orange)
    items_count[kind] -= 1
    play_sound(sfx_pickup)
    if kind == 'canned': hunger = min(100.0, hunger+40.0); hp = min(100.0, hp+5.0)
    elif kind == 'pickles': hunger = min(100.0, hunger+20.0); thirst = min(100.0, thirst+15.0); stress = max(0.0, stress-10.0)
    elif kind == 'harvest': hunger = min(100.0, hunger+30.0); thirst = min(100.0, thirst+10.0)
    elif kind == 'water': thirst = min(100.0, thirst+45.0)
    elif kind == 'cigs': stress = max(0.0, stress-40.0); hp = max(1.0, hp-2.0)
    refresh_ui_boxes()

# ============================================================
# ЛОГИКА СОХРАНЕНИЯ, НАСТРОЕК И КНОПОК МЕНЮ
# ============================================================
def apply_audio_volume():
    for sfx, base_vol in SFX_BASE_VOLUMES:
        if sfx:
            sfx.volume = base_vol * master_volume

def save_game(notify=False):
    if not has_started_game or game_over:
        if notify:
            show_message('Сначала начните игру!', color.orange)
        return False
    data = {
        'day': day, 'game_hour': game_hour,
        'hp': hp, 'hunger': hunger, 'thirst': thirst, 'stress': stress, 'warmth': warmth,
        'has_flashlight': has_flashlight, 'flashlight_on': flashlight_on,
        'has_shotgun': has_shotgun, 'ammo_loaded': ammo_loaded, 'ammo_reserve': ammo_reserve,
        'has_diesel_can': has_diesel_can, 'gen_fueled': gen_fueled, 'gen_running': gen_running,
        'tv_timer': tv_timer, 'tv_stage': tv_stage,
        'lamp_lit_time': lamp_lit_time, 'stove_lit_time': stove_lit_time,
        'door_closed': door_closed, 'door_hp': door_hp, 'radio_stage': radio_stage,
        'items_count': items_count,
        'player_pos': [player.x, player.y, player.z],
    }
    try:
        with open(SAVE_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
        if notify:
            play_sound(sfx_click)
            show_message('Игра сохранена!', color.hex('#00e6d2'))
        return True
    except Exception:
        if notify:
            show_message('Ошибка сохранения!', color.red)
        return False

def load_game():
    global day, game_hour, hp, hunger, thirst, stress, warmth, has_flashlight, flashlight_on, has_shotgun, ammo_loaded, ammo_reserve, has_diesel_can, gen_fueled, gen_running, tv_timer, tv_stage, lamp_lit_time, stove_lit_time, door_closed, door_hp, radio_stage
    if not os.path.exists(SAVE_PATH):
        return False
    try:
        with open(SAVE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        day = int(data.get('day', 1))
        game_hour = float(data.get('game_hour', 18.0))
        hp = float(data.get('hp', 100.0))
        hunger = float(data.get('hunger', 80.0))
        thirst = float(data.get('thirst', 80.0))
        stress = float(data.get('stress', 15.0))
        warmth = float(data.get('warmth', 100.0))
        has_flashlight = bool(data.get('has_flashlight', False))
        flashlight_on = bool(data.get('flashlight_on', False))
        flashlight.enabled = has_flashlight and flashlight_on
        flashlight_model.enabled = has_flashlight and flashlight_on
        has_shotgun = bool(data.get('has_shotgun', False))
        ammo_loaded = int(data.get('ammo_loaded', 0))
        ammo_reserve = int(data.get('ammo_reserve', 0))
        gun_model.enabled = has_shotgun
        has_diesel_can = bool(data.get('has_diesel_can', False))
        gen_fueled = bool(data.get('gen_fueled', False))
        gen_running = bool(data.get('gen_running', False))
        azs_light.enabled = gen_running
        shop_light.enabled = gen_running
        tv_timer = float(data.get('tv_timer', 0.0))
        tv_stage = int(data.get('tv_stage', 0))
        lamp_lit_time = float(data.get('lamp_lit_time', 0.0))
        stove_lit_time = float(data.get('stove_lit_time', 0.0))
        door_closed = bool(data.get('door_closed', False))
        door_hp = float(data.get('door_hp', 100.0))
        if door_closed and door_hp > 0:
            cabin_door.position = (cabin_pos.x, 1.35, cabin_pos.z+4.85); cabin_door.rotation_y = 0
        else:
            cabin_door.position = (cabin_pos.x-2.0, 1.35, cabin_pos.z+4.2); cabin_door.rotation_y = 90
        radio_stage = int(data.get('radio_stage', 0))
        saved_items = data.get('items_count', {})
        for k in items_count:
            if k in saved_items:
                items_count[k] = int(saved_items[k])
        pos = data.get('player_pos', [0, 1.0, 0])
        player.position = (float(pos[0]), float(pos[1]), float(pos[2]))
        refresh_ui_boxes()
        return True
    except Exception:
        return False

def _set_menu_visible(visible):
    menu_bg.enabled = visible
    menu_title.enabled = visible
    menu_subtitle.enabled = visible
    menu_company.enabled = visible
    btn_new_game.enabled = visible
    btn_continue.enabled = visible
    btn_save_game.enabled = visible and has_started_game and not game_over
    btn_settings.enabled = visible

def start_new_game():
    global menu_active, settings_open, has_started_game, game_over, death_sequence, day, game_hour, hp, hunger, thirst, stress, warmth, has_flashlight, flashlight_on, has_shotgun, ammo_loaded, ammo_reserve, has_diesel_can, gen_fueled, gen_running, tv_timer, tv_stage, lamp_lit_time, stove_lit_time, door_closed, door_hp, radio_stage, smoking_active
    play_sound(sfx_click)
    day = 1; game_hour = 18.0
    hp, hunger, thirst, stress, warmth = 100.0, 80.0, 80.0, 15.0, 100.0
    has_flashlight = False; flashlight_on = False; flashlight.enabled = False; flashlight_model.enabled = False
    has_shotgun = False; ammo_loaded = 0; ammo_reserve = 0; gun_model.enabled = False
    has_diesel_can = False; gen_fueled = False; gen_running = False
    azs_light.enabled = False; shop_light.enabled = False
    tv_timer = 0.0; tv_stage = 0; lamp_lit_time = 0.0; stove_lit_time = 0.0
    door_closed = False; door_hp = 100.0
    cabin_door.position = (cabin_pos.x-1.0, 1.35, cabin_pos.z+4.85); cabin_door.rotation_y = 0
    radio_stage = 0; smoking_active = False; cigarette_model.enabled = False
    game_over = False; death_sequence = 0
    screamer_ui.enabled = False; game_over_bg.enabled = False; game_over_text.enabled = False
    for k in items_count: items_count[k] = 0
    items_count['cigs'] = 1; items_count['wood'] = 1
    for z in zombies:
        try: destroy(z['entity'])
        except: pass
    zombies.clear()
    for obs in observers:
        try: destroy(obs['entity'])
        except: pass
    observers.clear()
    spawn_world_loot(is_first_day=True)
    train.x = 0.0
    player.position = (0, 1.0, 0); player.rotation = (0, 0, 0)
    camera.x = 0; camera.y = 0; camera.rotation_z = 0
    has_started_game = True
    menu_active = False; settings_open = False
    _set_menu_visible(False)
    _set_vhs_hud(True)
    settings_panel.enabled = False
    player.enabled = True; mouse.locked = True
    refresh_ui_boxes()
    show_message('Поезд ушел. Иди по трассе на юг к АЗС!', color.hex('#ff9f43'))

def continue_game():
    global menu_active, settings_open, has_started_game
    play_sound(sfx_click)
    if not has_started_game:
        if not load_game():
            show_message('Нет сохранения! Начните Новую Игру.', color.orange)
            return
        has_started_game = True
    menu_active = False; settings_open = False
    _set_menu_visible(False)
    _set_vhs_hud(True)
    settings_panel.enabled = False
    player.enabled = True; mouse.locked = True
    show_message('Возврат в игру...', color.hex('#00e6d2'))

def open_menu():
    global menu_active, settings_open
    play_sound(sfx_click)
    menu_active = True; settings_open = False
    player.enabled = False; mouse.locked = False
    settings_panel.enabled = False
    _set_vhs_hud(False)
    _set_menu_visible(True)

def open_settings():
    global settings_open
    play_sound(sfx_click)
    settings_open = True
    settings_panel.enabled = True

def close_settings():
    global settings_open
    play_sound(sfx_click)
    settings_open = False
    settings_panel.enabled = False

def change_volume(delta):
    global master_volume
    master_volume = max(0.0, min(1.0, round(master_volume + delta, 2)))
    apply_audio_volume()
    play_sound(sfx_click)
    vol_label.text = f'Громкость звука: {int(master_volume * 100)}%'

def change_sens(delta):
    global mouse_sens
    mouse_sens = max(15.0, min(100.0, mouse_sens + delta))
    player.mouse_sensitivity = Vec2(mouse_sens, mouse_sens)
    play_sound(sfx_click)
    sens_label.text = f'Чувствительность мыши: {int(mouse_sens)}'

def toggle_fps_counter():
    global fps_counter_enabled, fps_frames, fps_timer
    play_sound(sfx_click)
    fps_counter_enabled = not fps_counter_enabled
    fps_text.enabled = fps_counter_enabled
    fps_frames = 0; fps_timer = 0.0
    fps_btn.text = f'Счётчик FPS: {"ВКЛ" if fps_counter_enabled else "ВЫКЛ"}'

def toggle_fullscreen():
    play_sound(sfx_click)
    window.fullscreen = not window.fullscreen
    fs_btn.text = f'Полный экран: {"ВКЛ" if window.fullscreen else "ВЫКЛ"}'

# Кнопки главного меню (тёмные с чётким белым текстом, смещены правее и ниже)
BTN_X = 0.28
btn_new_game = Button(
    text='Новая Игра', parent=camera.ui, position=(BTN_X, -0.01), scale=(0.38, 0.072),
    color=rgba255(18, 20, 28, 235), highlight_color=color.hex('#4a1c24'), pressed_color=color.hex('#78202c'),
    text_color=color.white, z=-12, on_click=start_new_game, enabled=False
)
btn_continue = Button(
    text='Продолжить Игру', parent=camera.ui, position=(BTN_X, -0.105), scale=(0.38, 0.072),
    color=rgba255(18, 20, 28, 235), highlight_color=color.hex('#4a1c24'), pressed_color=color.hex('#78202c'),
    text_color=color.white, z=-12, on_click=continue_game, enabled=False
)
btn_save_game = Button(
    text='Сохранить Игру', parent=camera.ui, position=(BTN_X, -0.20), scale=(0.38, 0.072),
    color=rgba255(18, 20, 28, 235), highlight_color=color.hex('#1c4a3a'), pressed_color=color.hex('#20785a'),
    text_color=color.white, z=-12, on_click=lambda: save_game(notify=True), enabled=False
)
btn_settings = Button(
    text='Настройки', parent=camera.ui, position=(BTN_X, -0.295), scale=(0.38, 0.072),
    color=rgba255(18, 20, 28, 235), highlight_color=color.hex('#4a1c24'), pressed_color=color.hex('#78202c'),
    text_color=color.white, z=-12, on_click=open_settings, enabled=False
)

# Панель настроек
settings_panel = Entity(parent=camera.ui, model='quad', position=(0, 0), scale=(0.78, 0.64), color=rgba255(10, 12, 18, 245), z=-13, enabled=False)
Text(parent=settings_panel, text='НАСТРОЙКИ', position=(0, 0.39), origin=(0, 0), scale=(1.45, 1.8), color=color.hex('#00e6d2'), z=-1)

vol_label = Text(parent=settings_panel, text='Громкость звука: 100%', position=(-0.38, 0.20), origin=(-0.5, 0), scale=(1.05, 1.35), color=color.white, z=-1)
Button(parent=settings_panel, text='-', position=(0.14, 0.20), scale=(0.08, 0.08), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=lambda: change_volume(-0.1))
Button(parent=settings_panel, text='+', position=(0.28, 0.20), scale=(0.08, 0.08), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=lambda: change_volume(0.1))

sens_label = Text(parent=settings_panel, text='Чувствительность мыши: 40', position=(-0.38, 0.06), origin=(-0.5, 0), scale=(1.05, 1.35), color=color.white, z=-1)
Button(parent=settings_panel, text='-', position=(0.14, 0.06), scale=(0.08, 0.08), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=lambda: change_sens(-5.0))
Button(parent=settings_panel, text='+', position=(0.28, 0.06), scale=(0.08, 0.08), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=lambda: change_sens(5.0))

fps_btn = Button(parent=settings_panel, text='Счётчик FPS: ВЫКЛ', position=(0, -0.08), scale=(0.56, 0.085), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=toggle_fps_counter)
fs_btn = Button(parent=settings_panel, text='Полный экран: ВЫКЛ', position=(0, -0.20), scale=(0.56, 0.085), color=color.hex('#1f2430'), text_color=color.white, z=-1, on_click=toggle_fullscreen)
Button(parent=settings_panel, text='Назад', position=(0, -0.36), scale=(0.35, 0.085), color=color.hex('#4a1c24'), text_color=color.white, z=-1, on_click=close_settings)

# ============================================================
# ГЛАВНЫЙ ЦИКЛ (ОПТИМИЗИРОВАННЫЙ)
# ============================================================
_vhs_clean_state = False
_last_is_night = None
_sky_lerp_timer = 0.0
_last_rec_dot = None

def _dist_sq(a, b):
    dx = a.x - b.x; dy = a.y - b.y; dz = a.z - b.z
    return dx*dx + dy*dy + dz*dz

def update():
    global game_hour, day, game_over, hp, hunger, thirst, stress, warmth, tv_timer, tv_stage, lamp_lit_time, stove_lit_time, spawn_timer, door_hp, door_closed, smoking_active, smoking_timer, smoke_spawn_timer, footstep_cooldown, crackle_cooldown, wind_cooldown, observer_spawn_timer, ui_update_timer, raycast_timer, death_sequence, bob_timer, vhs_bar_y, vhs_glitch_timer, fps_frames, fps_timer, _vhs_clean_state, _last_is_night, _sky_lerp_timer, _last_rec_dot

    if fps_counter_enabled:
        fps_frames += 1
        fps_timer += time.dt
        if fps_timer >= 0.25:
            fps_text.text = f'FPS: {int(fps_frames / fps_timer)}'
            fps_frames = 0
            fps_timer = 0.0

    if splash_active or menu_active or game_over: return

    # БЫСТРАЯ ФИЗИКА РЕЛЬЕФА (O(1) без тяжёлого mesh-коллайдера)
    th = terrain_height(player.x, player.z)
    if th > 0.02 and player.y <= th + 0.05:
        player.y = th
        player.air_time = 0
        player.grounded = True

    # ТЕЛЕПОРТ ПРИ ПАДЕНИИ ПОД КАРТУ
    if player.y < -100:
        player.position = (0, 2, 0)
        player.rotation = (0, 0, 0)
        show_message("Вы упали в бездну... Телепортация на станцию.", color.red)

    # СКРИМЕР И СМЕРТЬ
    if hp <= 0.0 and death_sequence == 0:
        death_sequence = 1
        camera.rotation_z = 0
        _set_vhs_hud(False)
        play_sound(sfx_scream)
        screamer_ui.enabled = True
        player.enabled = False
        mouse.locked = False
        invoke(setattr, screamer_ui, 'enabled', False, delay=1.5)
        invoke(setattr, game_over_bg, 'enabled', True, delay=1.5)
        invoke(setattr, game_over_text, 'enabled', True, delay=1.5)
        game_over = True
        return

    if -10 <= train.x <= 140: train.x += time.dt * 15.0

    move_f = held_keys['w'] or held_keys['ц'] or held_keys['up arrow']; move_b = held_keys['s'] or held_keys['ы'] or held_keys['down arrow']
    move_l = held_keys['a'] or held_keys['ф'] or held_keys['left arrow']; move_r = held_keys['d'] or held_keys['в'] or held_keys['right arrow']
    is_moving = (not inv_open) and any([move_f, move_b, move_l, move_r])
    is_running = is_moving and (held_keys['shift'] or held_keys['left shift'] or held_keys['right shift'])
    player.speed = 10.5 if is_running else 6.5

    if is_moving:
        move_dir = (player.forward * (move_f - move_b) + player.right * (move_r - move_l))
        if move_dir.length_squared() > 0.001:
            move_dir = move_dir.normalized()
            if not any([held_keys['w'], held_keys['s'], held_keys['a'], held_keys['d']]):
                player.position += move_dir * player.speed * time.dt
            # Автоматический подъём на препятствия/предметы высотой до 30-35 см
            if player.grounded:
                hit_low = raycast(player.world_position + Vec3(0, 0.08, 0), move_dir, distance=0.68, ignore=[player])
                if hit_low.hit:
                    hit_high = raycast(player.world_position + Vec3(0, 0.36, 0), move_dir, distance=0.72, ignore=[player])
                    if not hit_high.hit:
                        down_hit = raycast(hit_low.world_point + move_dir * 0.22 + Vec3(0, 0.40, 0), Vec3(0, -1, 0), distance=0.45, ignore=[player])
                        if down_hit.hit:
                            step_h = down_hit.world_point.y - player.y
                            if 0.01 < step_h <= 0.35:
                                player.y = down_hit.world_point.y + 0.02

    # Плавное покачивание камеры (и усиленная тряска при беге на Shift)
    bob_roll = 0.0
    if is_moving and player.grounded:
        bob_timer += time.dt * (14.5 if is_running else 7.5)
        amp_y = 0.135 if is_running else 0.052
        amp_x = 0.085 if is_running else 0.032
        target_cy = math.sin(bob_timer * 2.0) * amp_y
        target_cx = math.cos(bob_timer) * amp_x
        bob_roll = math.cos(bob_timer) * (2.2 if is_running else 0.7)
        if is_running:
            target_cy += random.uniform(-0.012, 0.012)
            target_cx += random.uniform(-0.012, 0.012)
        camera.y = lerp(camera.y, target_cy, min(1.0, time.dt * 15.0))
        camera.x = lerp(camera.x, target_cx, min(1.0, time.dt * 15.0))
        gun_model.y = lerp(gun_model.y, -0.30 + math.sin(bob_timer * 2.0) * (0.035 if is_running else 0.018), min(1.0, time.dt * 15.0))
        flashlight_model.y = lerp(flashlight_model.y, -0.20 + math.sin(bob_timer * 2.0) * (0.028 if is_running else 0.015), min(1.0, time.dt * 15.0))
    else:
        camera.x = lerp(camera.x, 0.0, min(1.0, time.dt * 10.0))
        camera.y = lerp(camera.y, 0.0, min(1.0, time.dt * 10.0))
        gun_model.y = lerp(gun_model.y, -0.30, min(1.0, time.dt * 10.0))
        flashlight_model.y = lerp(flashlight_model.y, -0.20, min(1.0, time.dt * 10.0))

    # Лёгкий эффект VHS-камеры всегда + усиление при низком здоровье (< 50 HP)
    rec_on = (int(time.time() * 2.0) & 1) == 0
    if rec_on != _last_rec_dot:
        _last_rec_dot = rec_on
        vhs_rec_dot.enabled = rec_on
    vhs_bar_y -= time.dt * (0.18 if hp >= 50.0 else 0.45)
    if vhs_bar_y < -0.6:
        vhs_bar_y = 0.6
    vhs_track_bar.y = vhs_bar_y

    vhs_roll = 0.0
    if hp < 50.0:
        _vhs_clean_state = False
        vhs_k = max(0.0, min(1.0, (50.0 - hp) / 50.0))
        vhs_scanlines.color = rgba255(255, 255, 255, int(22 + 38 * vhs_k))
        vhs_track_bar.color = rgba255(210, 225, 255, int(18 + 30 * vhs_k))

        vhs_glitch_timer -= time.dt
        if vhs_glitch_timer <= 0.0:
            vhs_glitch_timer = random.uniform(0.06, 0.22)
            if random.random() < 0.35 + 0.4 * vhs_k:
                gy = random.uniform(-0.45, 0.45)
                gh = random.uniform(0.004, 0.014)
                vhs_chroma_r.y = gy + random.uniform(-0.004, 0.004)
                vhs_chroma_c.y = gy + random.uniform(-0.004, 0.004)
                vhs_chroma_r.scale_y = gh
                vhs_chroma_c.scale_y = gh
                a = int(28 + 48 * vhs_k)
                vhs_chroma_r.color = rgba255(255, 40, 60, a)
                vhs_chroma_c.color = rgba255(40, 240, 255, a)
                vhs_roll = random.uniform(-1.0, 1.0) * vhs_k
            else:
                vhs_chroma_r.color = rgba255(255, 40, 60, 0)
                vhs_chroma_c.color = rgba255(40, 240, 255, 0)
    elif not _vhs_clean_state:
        _vhs_clean_state = True
        vhs_scanlines.color = rgba255(255, 255, 255, 16)
        vhs_track_bar.color = rgba255(220, 235, 255, 14)
        vhs_chroma_r.color = rgba255(255, 40, 60, 0)
        vhs_chroma_c.color = rgba255(40, 240, 255, 0)
    camera.rotation_z = lerp(camera.rotation_z, bob_roll + vhs_roll, min(1.0, time.dt * 12.0))

    game_hour += time.dt * TIME_SPEED
    if game_hour >= 24.0:
        game_hour -= 24.0; day += 1; door_hp = 100.0; spawn_world_loot(is_first_day=False)
        for z in zombies:
            try: destroy(z['entity'])
            except: pass
        zombies.clear()
        if day >= 8: game_over = True; show_message('ВЫ ПЕРЕЖИЛИ 7 ДНЕЙ!', color.green); return
        save_game()
        show_message(f'День {day}/7.', color.hex('#00e6d2'))

    is_night = (game_hour >= 21.0 or game_hour < 5.0)
    if is_night != _last_is_night:
        _last_is_night = is_night
        _sky_lerp_timer = 3.0
        scene.fog_density = 0.036 if is_night else 0.018
    if _sky_lerp_timer > 0.0:
        _sky_lerp_timer -= time.dt
        lt = min(1.0, time.dt * 1.5)
        if is_night:
            sky_dome.color = lerp(sky_dome.color, color.hex('#0e121c'), lt)
            window.color = lerp(window.color, color.hex('#0e121c'), lt)
            scene.fog_color = lerp(scene.fog_color, color.hex('#141926'), lt)
            ambient_light.color = lerp(ambient_light.color, rgba255(62,72,92,255), lt)
            sun_light.color = lerp(sun_light.color, rgba255(55,65,85,255), lt)
        else:
            sky_dome.color = lerp(sky_dome.color, color.hex('#364354'), lt)
            window.color = lerp(window.color, color.hex('#364354'), lt)
            scene.fog_color = lerp(scene.fog_color, color.hex('#445264'), lt)
            ambient_light.color = lerp(ambient_light.color, rgba255(165,175,195,255), lt)
            sun_light.color = lerp(sun_light.color, rgba255(210,215,225,255), lt)

    if is_moving:
        move_mult = 1.6 if is_running else 1.0
        hunger -= time.dt * 0.08 * move_mult; thirst -= time.dt * 0.12 * move_mult

    footstep_cooldown -= time.dt
    if is_moving and footstep_cooldown <= 0: play_sound(sfx_footstep); footstep_cooldown = 0.30 if is_running else 0.42

    wind_cooldown -= time.dt
    if is_night and wind_cooldown <= 0:
        play_sound(sfx_wind)
        wind_cooldown = random.uniform(7.0, 14.0)

    p_pos = player.position
    if stove_lit_time > 0.0 and _dist_sq(p_pos, stove.position) < 64.0:
        crackle_cooldown -= time.dt
        if crackle_cooldown <= 0: play_sound(sfx_crackle); crackle_cooldown = 2.4
    else: crackle_cooldown = 0.0

    has_light = flashlight_on or (lamp_lit_time > 0.0 and _dist_sq(p_pos, kerosene_lamp.position) < 81.0) or (stove_lit_time > 0.0 and _dist_sq(p_pos, stove.position) < 81.0) or (gen_running and _dist_sq(p_pos, azs_pos) < 324.0)
    if is_night and not has_light: stress += time.dt * 0.45

    if hunger <= 0.0: hunger = 0.0; hp -= time.dt * 2.0
    if thirst <= 0.0: thirst = 0.0; hp -= time.dt * 3.0
    if stress >= 100.0: stress = 100.0; hp -= time.dt * 2.0

    if lamp_lit_time > 0.0:
        lamp_lit_time -= time.dt
        if not lamp_light.enabled: lamp_light.enabled = True
    else:
        lamp_lit_time = 0.0
        if lamp_light.enabled: lamp_light.enabled = False

    if stove_lit_time > 0.0:
        stove_lit_time -= time.dt
        if not stove_light.enabled: stove_light.enabled = True
        if _dist_sq(p_pos, stove.position) < 49.0: warmth = min(100.0, warmth + time.dt*8.0)
    else:
        stove_lit_time = 0.0
        if stove_light.enabled: stove_light.enabled = False
        if is_night: warmth -= time.dt*0.8; warmth = max(0.0, warmth); hp -= time.dt*2.0 if warmth <= 0 else 0

    if gen_running:
        tv_timer += time.dt
        if tv_stage == 1:
            if tv_timer >= 5.0: tv_stage = 2; show_message('ТВ ЭФИР: Зомби-апокалипсис!', color.red)

    if is_night:
        spawn_timer -= time.dt
        if spawn_timer <= 0.0 and len(zombies) < (3 + day): spawn_zombie(); spawn_timer = max(8.0, 18.0 - day*1.3)

    for z_data in zombies[:]:
        z = z_data['entity']
        if not z: zombies.remove(z_data); continue
        z.look_at(Vec3(player.x, z.y, player.z)); dist_p_sq = _dist_sq(z.position, p_pos); dist_d_sq = _dist_sq(z.position, cabin_door.position)
        if door_closed and dist_d_sq < 4.0:
            door_hp -= time.dt * 14.0
            if door_hp <= 0.0: door_closed = False; cabin_door.position = (cabin_pos.x-2.0, 1.35, cabin_pos.z+4.2); cabin_door.rotation_y = 90; play_sound(sfx_door); show_message('ЗОМБИ ВЫБИЛИ ДВЕРЬ!', color.red)
        elif dist_p_sq >= 4.0:
            z.position += z.forward * time.dt * (2.8 + day*0.25)
            z.y = terrain_height(z.x, z.z) + 1.1
        else: hp -= time.dt * 18.0; stress = min(100.0, stress + time.dt*8.0)

    observer_spawn_timer -= time.dt
    if observer_spawn_timer <= 0.0: spawn_observer(); observer_spawn_timer = max(4.0, 16.0 - stress*0.12) * random.uniform(0.85, 1.35)
    for obs in observers[:]:
        if not obs['entity']: observers.remove(obs); continue
        obs['entity'].look_at(Vec3(player.x, obs['entity'].y, player.z)); obs['timer'] -= time.dt
        obs['entity'].y = terrain_height(obs['entity'].x, obs['entity'].z) + 1.1 + math.sin(time.time()*2.0)*0.05
        if obs['timer'] <= 0.0: destroy(obs['entity']); observers.remove(obs)

    if smoking_active:
        smoking_timer -= time.dt; cigarette_model.y = -0.35 + math.sin(time.time()*3.0)*0.01; cigarette_model.rotation_z = -15 + math.sin(time.time()*2.0)*3.0
        cigarette_ember.color = rgba255(255, int(100 * (0.8+math.sin(time.time()*8.0)*0.2)), 20, 255)
        smoke_spawn_timer -= time.dt
        if smoke_spawn_timer <= 0.0: spawn_smoke_puff(); smoke_spawn_timer = 0.3
        stress = max(0.0, stress - time.dt * (25.0/SMOKING_DURATION))
        if smoking_timer <= 0.0: smoking_active = False; cigarette_model.enabled = False

    for sp in smoke_particles[:]:
        sp['age'] += time.dt
        if sp['age'] >= sp['life'] or not sp['entity']: destroy(sp['entity']); smoke_particles.remove(sp); continue
        sp['entity'].position += sp['vel'] * time.dt; sp['vel'] = sp['vel'] * 0.98
        t = sp['age'] / sp['life']; sp['entity'].scale = 0.05 + t*0.16; c = sp['entity'].color
        sp['entity'].color = Color(c.r, c.g, c.b, 0.62 * (1.0 - t))

    ui_update_timer -= time.dt
    if ui_update_timer <= 0.0:
        ui_update_timer = 0.1
        h_int = int(game_hour); m_int = int((game_hour - h_int) * 60)
        new_vhs_t = f'OCT {min(31, 24+day):02d} 1998  {h_int:02d}:{m_int:02d}'
        if vhs_cam_time.text != new_vhs_t:
            vhs_cam_time.text = new_vhs_t
        gun_str = f'Двустволка: {ammo_loaded}/2 (запас: {ammo_reserve})' if has_shotgun else 'Оружие: нет'
        new_hud = f'День: {day}/7  |  Время: {h_int:02d}:{m_int:02d} {"(НОЧЬ)" if is_night else "(ДЕНЬ)"}\nHP: {int(hp)}%  |  Тепло: {int(warmth)}%\n{gun_str}  |  Радио: {items_count["radio_part"]}/4'
        if hud_stats.text != new_hud:
            hud_stats.text = new_hud
        for key, val in [('hunger', hunger), ('thirst', thirst), ('stress', stress)]:
            v = max(0.0, min(1.0, val/100.0)); bar = stat_bars[key]['fill']
            bar.scale_x = max(0.001, BAR_WIDTH * v); bar.x = BAR_X - BAR_WIDTH/2 + (BAR_WIDTH * v)/2
        for e in vignette_hp: e.color = rgba255(200, 0, 0, int((70.0-hp)/70.0*140.0 * (math.sin(time.time()*4.0)*0.3+0.7))) if hp < 70.0 else rgba255(0,0,0,0)
        for e in vignette_stress: e.color = rgba255(0, 0, 0, int((stress-40.0)/60.0*140.0)) if stress > 40.0 else rgba255(0,0,0,0)
        if inv_open: refresh_ui_boxes()

    raycast_timer -= time.dt
    if raycast_timer <= 0.0:
        raycast_timer = 0.1
        hit = raycast(camera.world_position, camera.forward, distance=4.2, ignore=[player])
        if hit.hit and hit.entity and not inv_open:
            n = hit.entity.name
            if n == 'diesel_can': interact_hint.text = '[E] Взять канистру'
            elif n == 'generator': interact_hint.text = 'Генератор работает' if gen_running else ('[E] Запустить генератор' if gen_fueled else '[E] Залить солярку')
            elif n == 'flashlight_pickup': interact_hint.text = '[E] Подобрать фонарик'
            elif n == 'shotgun_pickup': interact_hint.text = '[E] Взять двустволку'
            elif n == 'ammo_box_20': interact_hint.text = '[E] Взять патроны'
            elif n == 'cabin_door': interact_hint.text = f'[E] {"Открыть" if door_closed else "Запереть"} дверь ({int(door_hp)}%)'
            elif n == 'kerosene_lamp': interact_hint.text = '[E] Зажечь лампу'
            elif n == 'stove': interact_hint.text = '[E] Растопить печь'
            elif n == 'water_well': interact_hint.text = '[E] Попить воды'
            elif n == 'military_radio': interact_hint.text = '[E] Использовать радио'
            elif n and n.startswith('item_'): interact_hint.text = f'[E] Взять: {ITEM_NAMES_RU.get(n.replace("item_", ""), "Предмет")}'
            else: interact_hint.text = ''
        else: interact_hint.text = ''

# ============================================================
# УПРАВЛЕНИЕ
# ============================================================
def input(key):
    global inv_open, flashlight_on, has_flashlight, has_shotgun, ammo_loaded, ammo_reserve, has_diesel_can, gen_fueled, gen_running, tv_stage, lamp_lit_time, stove_lit_time, door_closed, thirst, radio_stage, game_over, smoking_active, smoking_timer, smoke_spawn_timer

    if splash_active:
        if key == 'space':
            play_sound(sfx_click)
            hide_splash()
        return

    if key == 'f11':
        toggle_fullscreen()
        return

    if key == 'escape':
        if inv_open:
            inv_open = False; inv_panel.enabled = False; inv_title.enabled = False; inv_body.enabled = False
            player.enabled = True; mouse.locked = True
        elif settings_open:
            close_settings()
        elif not menu_active and not game_over:
            open_menu()
        elif menu_active and has_started_game:
            continue_game()
        return

    if menu_active or game_over: return

    if key == 'f5':
        save_game(notify=True)
        return

    if key in ('i', 'ш'):
        inv_open = not inv_open; inv_panel.enabled = inv_open; inv_title.enabled = inv_open; inv_body.enabled = inv_open
        player.enabled = not inv_open; mouse.locked = not inv_open
        play_sound(sfx_click)
        refresh_ui_boxes(); return
    if inv_open: return

    if key == '1': use_consumable('canned')
    elif key == '2': use_consumable('water')
    elif key == '3': use_consumable('cigs')
    elif key == '4': use_consumable('pickles')

    if key in ('f', 'а'):
        if has_flashlight:
            flashlight_on = not flashlight_on
            flashlight.enabled = flashlight_on
            flashlight_model.enabled = flashlight_on
            play_sound(sfx_click)
        else: show_message('У вас нет фонарика!', color.orange)

    if key in ('c', 'с'):
        if not smoking_active:
            if items_count['cigs'] > 0:
                items_count['cigs'] -= 1; smoking_active = True; smoking_timer = SMOKING_DURATION; smoke_spawn_timer = 0.0
                cigarette_model.enabled = True; play_sound(sfx_drag); show_message('Вы закурили...', color.hex('#bdc3c7')); refresh_ui_boxes()
            else: show_message('Нет сигарет!', color.orange)

    if key in ('r', 'к') and has_shotgun:
        needed = 2 - ammo_loaded
        if needed > 0 and ammo_reserve > 0:
            load = min(needed, ammo_reserve); ammo_loaded += load; ammo_reserve -= load
            play_sound(sfx_reload)
            show_message(f'Перезаряжено: {ammo_loaded}/2', color.white)

    if key == 'left mouse down' and has_shotgun:
        if ammo_loaded > 0:
            ammo_loaded -= 1; gun_model.z = 0.55; invoke(setattr, gun_model, 'z', 0.7, delay=0.12); play_sound(sfx_shotgun)
            hit = raycast(camera.world_position, camera.forward, distance=20.0, ignore=[player])
            if hit.hit and hit.entity and hit.entity.name == 'zombie':
                for z in zombies[:]:
                    if z['entity'] == hit.entity:
                        z['hp'] -= 1
                        if z['hp'] <= 0: destroy(hit.entity); zombies.remove(z); show_message('Зомби уничтожен!', color.hex('#00e6d2'))
                        else: hit.entity.position -= hit.entity.forward * 2.5; show_message('Попадание!', color.orange)
        else:
            play_sound(sfx_click)
            show_message('Пусто! Нажмите [R]', color.red)

    if key in ('e', 'у'):
        hit = raycast(camera.world_position, camera.forward, distance=4.2, ignore=[player])
        if hit.hit and hit.entity:
            n = hit.entity.name
            if n == 'diesel_can': has_diesel_can = True; destroy(hit.entity); play_sound(sfx_pickup); show_message('Взята канистра!')
            elif n == 'generator':
                if not gen_fueled:
                    if has_diesel_can: gen_fueled = True; has_diesel_can = False; play_sound(sfx_pickup); show_message('Бак заправлен!')
                    else: play_sound(sfx_click); show_message('Нужна солярка!', color.orange)
                elif not gen_running: gen_running = True; azs_light.enabled = True; shop_light.enabled = True; tv_stage = 1; play_sound(sfx_generator); show_message('Генератор запущен!')
            elif n == 'flashlight_pickup': has_flashlight = True; flashlight_on = True; flashlight.enabled = True; flashlight_model.enabled = True; destroy(hit.entity); play_sound(sfx_pickup); show_message('Взят фонарик!')
            elif n == 'shotgun_pickup': has_shotgun = True; ammo_loaded = 2; gun_model.enabled = True; destroy(hit.entity); play_sound(sfx_reload); show_message('Взята двустволка!')
            elif n == 'ammo_box_20': ammo_reserve += 20; destroy(hit.entity); play_sound(sfx_reload); show_message('+20 патронов!')
            elif n == 'cabin_door':
                if door_hp <= 0: show_message('Дверь сломана!', color.red); return
                door_closed = not door_closed
                play_sound(sfx_door)
                if door_closed: cabin_door.position = (cabin_pos.x, 1.35, cabin_pos.z+4.85); cabin_door.rotation_y = 0; show_message('Дверь заперта.')
                else: cabin_door.position = (cabin_pos.x-2.0, 1.35, cabin_pos.z+4.2); cabin_door.rotation_y = 90
            elif n == 'kerosene_lamp':
                if items_count['kerosene'] > 0: items_count['kerosene'] -= 1; lamp_lit_time += 240.0; play_sound(sfx_click); show_message('Лампа зажжена!')
                else: show_message('Нет керосина!', color.orange)
            elif n == 'stove':
                if items_count['wood'] > 0: items_count['wood'] -= 1; stove_lit_time += 120.0; play_sound(sfx_crackle); show_message('Печь растоплена!')
                else: show_message('Нет дров!', color.orange)
            elif n == 'water_well': thirst = min(100.0, thirst+35.0); play_sound(sfx_pickup); show_message('Вы попили воды.')
            elif n == 'military_radio':
                play_sound(sfx_click)
                if radio_stage == 0: radio_stage = 1; show_message('ВОЕННЫЙ ЭФИР: Соберите 4 детали!', color.hex('#2ecc71'))
                elif items_count['radio_part'] >= 4: game_over = True; show_message('СВЯЗЬ УСТАНОВЛЕНА! ПОБЕДА!', color.green)
                else: show_message(f'Нужно деталей: {items_count["radio_part"]}/4.')
            elif n and n.startswith('item_'):
                kind = n.replace('item_', '')
                items_count[kind] += 1
                try: loot_entities.remove(hit.entity)
                except: pass
                destroy(hit.entity); play_sound(sfx_pickup); show_message(f'Подобрано: {ITEM_NAMES_RU.get(kind, "Предмет")}')
        refresh_ui_boxes()

refresh_ui_boxes()
app.run()