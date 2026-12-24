# Placeholder app icon (TODO Phase 3b): the player's face, visor and whip ponytail on bright beach water.
# Renders her from player.blend (game mesh, toon look), then builds the icon files with numpy:
#   unity/Assets/_Game/Art/Icon/AppIcon_1024.png                  full icon, 1024x1024
#   unity/Assets/_Game/Art/Icon/AppIcon_Adaptive_Foreground.png   Android adaptive layer, 432x432, transparent
#   unity/Assets/_Game/Art/Icon/AppIcon_Adaptive_Background.png   Android adaptive layer, 432x432
#   art/renders/app_icon_v<N>.png                                 preview sheet for David
# Run without the Blender window (nothing is saved to player.blend):
#   blender --background art/blender/player.blend --python art/blender/build_icon.py
# or through the MCP add-on with player.blend open:
#   ns = {'__file__': r"...\build_icon.py"}; exec(open(ns['__file__']).read(), ns); ns['build']()
# Framing rule (ART_BIBLE): the face and the hair shape, never the body.
import bpy, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ICON_DIR = os.path.join(ROOT, 'unity', 'Assets', '_Game', 'Art', 'Icon')
RENDERS = os.path.join(ROOT, 'art', 'renders')
TMP = os.path.join(bpy.app.tempdir, 'bs_icon')
VERSION = 1

P = {'__file__': os.path.join(HERE, 'build_player_poses.py')}      # pose helpers and the sunburst world
exec(open(P['__file__']).read(), P)

WATER = ('#18B4E8', '#5FD8FA')          # sunburst rays: bright beach water
OUTLINE = 0.0065                        # metres; thicker toon outline than the pose renders, for 48 px
STICKER = '#FFFFFF'                     # white sticker edge around her
# camera: just under eye level (so the visor never hides her eyes) and a little to her right, long lens
CAM = dict(pos=(-0.55, -2.6, 1.40), lens=85)
ICON_SHOT = dict(target=(0.10, 0.0, 1.56), width=0.64)            # width = metres across the frame; bottom edge
ADAPT_SHOT = dict(target=(0.10, 0.0, 1.60), width=0.64 * 108 / 66)  # crops at her collar. Adaptive: the same
                                                                  # picture with head and ponytail in the 66 dp safe circle
PONYTAIL = (30, 4, 4, 6, 8)                                      # degrees a link, out to screen right
CUT_DP = 37                                                       # adaptive layer: nothing of her past 37 dp from
                                                                  # the centre, just outside the 36 dp launcher mask


# ---------------------------------------------------------------- pose
def pose():
    """Shoulders turned away, face back to the lens with a tilt, ponytail whipped up and out to screen right."""
    P['reset']()
    turn, aim, r = P['turn'], P['aim'], P['rig']()
    for s, x in (('L', 1), ('R', -1)):                             # arms down out of the T-pose
        P['upd']()
        sh = r.pose.bones[f'upper_arm_fk.{s}'].head.copy()
        aim(f'upper_arm_fk.{s}', sh + Vector((0.16 * x, 0.03, -1.0)))
    turn('chest', (0, 0, 1), 24)
    turn('chest', (0, 1, 0), 6)
    turn('neck', (0, 0, 1), -10)
    turn('head', (0, 0, 1), -26)
    turn('head', (0, 1, 0), -10)
    turn('head', (1, 0, 0), 7)
    for i, deg in enumerate(PONYTAIL, 1):                          # swing the whole tail out, keeping its own shape
        turn(f'ponytail.0{i}', (0, 1, 0), -deg)


def game_mesh(outline=OUTLINE):
    """Render the game mesh (what the phone shows; its ponytail is skinned as one shape) with a bold outline."""
    G = {'__file__': os.path.join(HERE, 'build_player_game.py')}
    exec(open(G['__file__'], encoding='utf-8').read(), G)
    G['show_game'](True, outline=outline)


# ---------------------------------------------------------------- renders
def _camera(target, width, size):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith(('PoseCam', 'PoseSun', 'IconCam', 'IconSun', 'PoseBlob')):
            bpy.data.objects.remove(o, do_unlink=True)
    cam = bpy.data.objects.new('IconCam', bpy.data.cameras.new('IconCam'))
    sc.collection.objects.link(cam)
    cam.data.lens = CAM['lens']
    tgt = Vector(target)
    d = (Vector(CAM['pos']) - Vector(ICON_SHOT['target'])).normalized()
    dist = width * CAM['lens'] / cam.data.sensor_width
    cam.location = tgt + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('IconSun', bpy.data.lights.new('IconSun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy, sun.data.angle = 4, 0.0
    sun.data.use_shadow = False                                    # clean two-band shading: no visor shadow on her face
    sun.rotation_euler = Vector((0.45, 1.0, -0.55)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'


def render_girl(name, shot, size):
    sc = bpy.context.scene
    _camera(shot['target'], shot['width'], size)
    P['sunburst_world'](*WATER)                                    # keeps the same fill light as the pose renders
    sc.render.film_transparent = True
    sc.render.filepath = os.path.join(TMP, name)
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def render_water(name, size, center=(0.5, 0.5), rays=12):
    sc = bpy.context.scene
    _camera(ICON_SHOT['target'], ICON_SHOT['width'], size)
    P['sunburst_world'](*WATER, rays=rays, center=center)
    hidden = [o for o in sc.objects if not o.hide_render]
    for o in hidden:
        o.hide_render = True
    sc.render.film_transparent = False
    sc.render.filepath = os.path.join(TMP, name)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    return sc.render.filepath


# ---------------------------------------------------------------- numpy image helpers (sRGB values, top row first)
def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new('icon_out', w, h, alpha=True)
    img.alpha_mode = 'STRAIGHT'
    img.pixels.foreach_set(np.clip(arr[::-1], 0, 1).astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return path


def half(a):
    h, w = a.shape[:2]
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:]                                     # average premultiplied so edges stay clean
    pm = pm.reshape(h // 2, 2, w // 2, 2, 4).mean(axis=(1, 3))
    al = np.maximum(pm[..., 3:], 1e-6)
    pm[..., :3] /= al
    return pm


def shrink(a, size):
    """Area-average down to size x size (any ratio)."""
    while a.shape[0] >= size * 2 and a.shape[0] % 2 == 0:
        a = half(a)
    n = a.shape[0]
    if n == size:
        return a
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:]
    edges = np.linspace(0, n, size + 1)
    W = np.zeros((size, n), dtype=np.float32)
    for i in range(size):
        lo, hi = edges[i], edges[i + 1]
        for j in range(int(lo), min(int(math.ceil(hi)), n)):
            W[i, j] = min(hi, j + 1) - max(lo, j)
        W[i] /= W[i].sum()
    out = np.einsum('ij,jkc->ikc', W, pm)
    out = np.einsum('ij,kjc->kic', W, out)
    out[..., :3] /= np.maximum(out[..., 3:], 1e-6)
    return out


def grow(alpha, px):
    """Dilate a mask by about px pixels (alternating 4- and 8-neighbour steps: a rough circle)."""
    m = alpha.copy()
    for i in range(px):
        p = np.pad(m, 1)
        n = np.maximum.reduce([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        if i % 2:
            n = np.maximum.reduce([n, p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]])
        m = n
    return m


def over(top, bottom):
    a = top[..., 3:]
    out = bottom.copy()
    out[..., :3] = top[..., :3] * a + bottom[..., :3] * (1 - a)
    out[..., 3:] = a + bottom[..., 3:] * (1 - a)
    return out


def flat(hexc, shape, alpha):
    h = hexc.lstrip('#')
    out = np.empty(shape[:2] + (4,), dtype=np.float32)
    out[..., :3] = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    out[..., 3] = alpha
    return out


def sticker(girl, px):
    """Her render with a white edge around the silhouette."""
    return over(girl, flat(STICKER, girl.shape, grow(girl[..., 3], px)))


def cut_circle(a, dp):
    """Keep only what lies within dp (of the 108 dp layer) of the centre: her body never shows past the mask."""
    n = a.shape[0]
    y, x = (np.mgrid[0:n, 0:n] + 0.5) - n / 2
    out = a.copy()
    out[..., 3] *= np.clip(n * dp / 108 - np.hypot(x, y) + 0.5, 0, 1)
    return out


def masked(a, kind):
    """Launcher mask preview: 'circle' or 'squircle' (superellipse)."""
    n = a.shape[0]
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    e = 2.0 if kind == 'circle' else 4.6
    d = (np.abs(x) ** e + np.abs(y) ** e) ** (1 / e)
    out = a.copy()
    out[..., 3] *= np.clip((1 - d) * n / 2 + 0.5, 0, 1)
    return out


def paste(sheet, a, x, y):
    h, w = a.shape[:2]
    sheet[y:y + h, x:x + w] = over(a, sheet[y:y + h, x:x + w])


def blow_up(a, k):
    return a.repeat(k, axis=0).repeat(k, axis=1)


# ---------------------------------------------------------------- the icon
def build(version=VERSION):
    os.makedirs(ICON_DIR, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    pose()
    game_mesh()
    girl = load(render_girl('girl_icon.png', ICON_SHOT, 2048))
    girl_a = load(render_girl('girl_adaptive.png', ADAPT_SHOT, 1728))
    water = load(render_water('water_icon.png', 2048, center=(0.5, 0.52)))
    water_a = load(render_water('water_adaptive.png', 1728, center=(0.5, 0.52)))

    icon = half(over(sticker(girl, 26), water))
    fg = shrink(sticker(cut_circle(girl_a, CUT_DP), 14), 432)
    bg = shrink(water_a, 432)
    out = [save(icon, os.path.join(ICON_DIR, 'AppIcon_1024.png')),
           save(fg, os.path.join(ICON_DIR, 'AppIcon_Adaptive_Foreground.png')),
           save(bg, os.path.join(ICON_DIR, 'AppIcon_Adaptive_Background.png'))]

    # preview sheet: the full icon, the adaptive pair under two launcher masks, and everything at 48 px
    adaptive = over(fg, bg)[72:360, 72:360]                        # launchers show the middle 72 of 108 dp
    circle, squircle = masked(adaptive, 'circle'), masked(adaptive, 'squircle')
    sheet = flat('#22252E', (760, 1560), 1.0)
    paste(sheet, shrink(icon, 640), 40, 60)
    paste(sheet, circle, 740, 60)
    paste(sheet, squircle, 1060, 60)
    safe = over(fg, bg)                                            # whole 108 dp layer with the 66 dp safe circle drawn
    n = safe.shape[0]
    y, x = (np.mgrid[0:n, 0:n] + 0.5) - n / 2
    ring = np.abs(np.hypot(x, y) - n * 33 / 108) < 2.0
    safe[ring] = (1.0, 0.24, 0.55, 1.0)
    paste(sheet, shrink(safe, 288), 740, 400)
    for i, small in enumerate((shrink(icon, 48), shrink(circle, 48), shrink(squircle, 48))):
        paste(sheet, small, 1060 + i * 160 + 48, 400)              # real size
        paste(sheet, blow_up(small, 3), 1060 + i * 160, 480)       # the same pixels, 3x, to judge the read
    out.append(save(sheet, os.path.join(RENDERS, f'app_icon_v{version}.png')))
    return out


if __name__ == '__main__' and bpy.app.background:
    print('ICON', build())
