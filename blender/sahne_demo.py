"""Demo sahne: Kiraci Uzayli oturma odasi, Zip ve Tobi (Blender Cycles).

python3 sahne_demo.py --out out/demo_####.png --frames 1-72 --res 1080x1920 --samples 48
python3 sahne_demo.py --still 36 --res 540x960 --samples 32 --out out/still.png
"""
import sys, os, math, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import orgu3d as O

ap = argparse.ArgumentParser()
ap.add_argument('--out', default='out/demo_####.png')
ap.add_argument('--frames', default='1-72')
ap.add_argument('--still', type=int, default=None)
ap.add_argument('--res', default='1080x1920')
ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--blend', default=None, help='sahneyi .blend olarak da kaydet')
a = ap.parse_args()
W, H = map(int, a.res.split('x'))

sc = O.temiz_sahne()
O.render_ayar(sc, W, H, a.samples)
sc.frame_start, sc.frame_end = 1, 72

# ------------------------------------------------------------ dunya ve oda
w = bpy.data.worlds.new('dunya'); sc.world = w
wn = w.node_tree.nodes; bg = wn.get('Background') or wn.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = O.hex_rgb('#2a3350'); bg.inputs['Strength'].default_value = 0.35

def kutu(ad, olcek, konum, mat, bevel=0.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=konum, rotation=rot)
    o = bpy.context.active_object; o.name = ad; o.scale = olcek
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 4
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    return o

m_zemin = O.mat_duz('zemin', '#9a6a44', 0.55, desen='ahsap', olcek=6)
m_duvar = O.mat_duz('duvar', '#e7c9a2', 0.9, desen='duvar')
m_duvar2 = O.mat_duz('duvar2', '#6f8fae', 0.9, desen='duvar')
m_kanepe = O.mat_duz('kanepe', '#c4553f', 0.9, desen='kumas')
m_hali = O.mat_iplik('hali', '#3d6a8a', ilmek=220, sira=10, kabarma=0.7, renk2='#e9d6a8')
m_ahsap = O.mat_duz('ahsap', '#6a4428', 0.5, desen='ahsap', olcek=10)
m_gok = O.mat_isik('gok', '#ffd9a0', 3.0)

kutu('zemin', (8, 8, 0.1), (0, 0, -0.05), m_zemin, 0)
kutu('arka_duvar', (8, 0.1, 5), (0, 2.2, 2.5), m_duvar, 0)
kutu('yan_duvar', (0.1, 8, 5), (-2.6, 0, 2.5), m_duvar2, 0)
# pencere: arka duvarda bosluk yerine parlak gok paneli + cerceve
kutu('gok', (1.5, 0.02, 1.2), (0.9, 2.14, 1.75), m_gok, 0)
for x, z, sx, sz in ((0.9, 2.37, 1.65, 0.08), (0.9, 1.13, 1.65, 0.08), (0.11, 1.75, 0.08, 1.3), (1.69, 1.75, 0.08, 1.3), (0.9, 1.75, 0.05, 1.2)):
    kutu('cerceve', (sx, 0.08, sz), (x, 2.12, z), m_ahsap, 0.01)
# kanepe
kutu('kanepe_oturma', (1.7, 0.75, 0.38), (-1.3, 1.55, 0.32), m_kanepe, 0.12)
kutu('kanepe_sirt', (1.7, 0.25, 0.75), (-1.3, 1.95, 0.72), m_kanepe, 0.12)
for s in (-1, 1):
    kutu('kanepe_kol', (0.22, 0.75, 0.55), (-1.3 + s * 0.9, 1.55, 0.45), m_kanepe, 0.1)
# orgu yastik
O.kure('yastik', 0.22, (1, 0.45, 1), (-1.75, 1.75, 0.68), O.mat_iplik('yastikM', '#f2c64a', 40, 30, renk2='#f6f0e2'))
# yuvarlak orgu hali
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.3, depth=0.03, location=(0.2, 0.3, 0.015))
h = bpy.context.active_object; h.data.materials.append(m_hali)
for p in h.data.polygons: p.use_smooth = True
# lambader
kutu('lamba_ayak', (0.05, 0.05, 1.4), (1.8, 1.6, 0.7), m_ahsap, 0.01)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.32, radius2=0.18, depth=0.36, location=(1.8, 1.6, 1.5))
ab = bpy.context.active_object; ab.data.materials.append(O.mat_duz('abajur', '#f6e7c8', 0.9, desen='kumas'))
lp = bpy.data.lights.new('lamba', 'POINT'); lp.energy = 60; lp.color = (1.0, 0.72, 0.42); lp.shadow_soft_size = 0.12
lo = bpy.data.objects.new('lamba', lp); sc.collection.objects.link(lo); lo.location = (1.8, 1.6, 1.45)
# saksida yesil top bitki
kutu('saksi', (0.28, 0.28, 0.3), (-2.1, 0.9, 0.15), O.mat_duz('saksiM', '#d9774a', 0.7), 0.05)
for i, (x, y, z, r) in enumerate(((-2.1, 0.9, 0.48, 0.2), (-2.0, 0.85, 0.62, 0.15), (-2.2, 0.95, 0.6, 0.14))):
    O.kure(f'bitki{i}', r, (1, 1, 1), (x, y, z), O.mat_iplik(f'bitkiM{i}', '#4f9a5a', 22, 40, kabarma=0.9))

# ------------------------------------------------------------ isiklar
def alan(ad, guc, renk, konum, hedef, boyut=1.5):
    l = bpy.data.lights.new(ad, 'AREA'); l.energy = guc; l.color = renk; l.size = boyut
    o = bpy.data.objects.new(ad, l); sc.collection.objects.link(o); o.location = konum
    yon = Vector(hedef) - Vector(konum)
    o.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    return o

alan('pencere_isigi', 260, (1.0, 0.86, 0.66), (0.9, 2.05, 1.8), (0.0, 0.0, 0.6), 1.4)
alan('anahtar', 140, (1.0, 0.93, 0.85), (-1.8, -2.2, 2.4), (0, 0.3, 0.7), 2.0)
alan('kenar', 120, (0.62, 0.75, 1.0), (2.2, 1.0, 1.9), (0, 0.3, 0.9), 1.0)
alan('dolgu', 30, (1.0, 0.9, 0.8), (0.3, -3.0, 0.8), (0, 0.3, 0.6), 3.0)

# ------------------------------------------------------------ karakterler (kadro.js LOOK ile ayni alanlar)
LOOK = {
    'zip': {'yarn': '#86d45a', 'antenna': '#f25a9a', 'tie': '#5a7ae0', 'bigEyes': True, 'headR': 164, 'height': 1.38},
    'tobi': {'yarn': '#f2b43c', 'fat': True, 'cloth': '#2f9a8e', 'hair': {'style': 'kisa', 'color': '#6a3a24'}, 'headR': 158, 'height': 1.6},
}
zip_ = O.Karakter('zip', LOOK['zip'], (0.45, 0.15, 0.03))
tobi = O.Karakter('tobi', LOOK['tobi'], (-0.35, 0.55, 0.03))
zip_.kok.rotation_euler = (0, 0, math.radians(-22))
tobi.kok.rotation_euler = (0, 0, math.radians(28))
# Tobi'nin elinde kurabiye
kur = O.kure('kurabiye', 0.07, (1, 1, 0.35), (0, -0.03, 0.36 * 1.0 + 0.06), O.mat_iplik('kurabiyeM', '#c8894a', 18, 60, kabarma=0.9), tobi.kollar[1])

# ------------------------------------------------------------ animasyon (3 sn): Zip heyecanla ziplar, Tobi kafasini cevirir
tobi.nefes(1, 72, 40, 0.03)
zip_.nefes(1, 72, 28, 0.02)
for k in (zip_, tobi):
    k.kafa_egi(1, 0, 0, 0)
zip_.kirp(10); zip_.kirp(52)
tobi.kirp(30)
zip_.zipla(18, 0.2, 14); zip_.zipla(34, 0.14, 12)
zip_.kol(-1, 1, 0.3); zip_.kol(1, 1, 0.3)
zip_.kol(-1, 20, 2.4); zip_.kol(1, 20, 2.4)
zip_.kol(-1, 46, 2.2); zip_.kol(1, 46, 2.5)
zip_.kol(-1, 60, 0.35); zip_.kol(1, 60, 0.35)
zip_.kafa_egi(46, 0, 0.18, 0); zip_.kafa_egi(72, 0, -0.08, 0.1)
for i, piv in enumerate(zip_.antenler):  # anten salinimi
    for f in range(1, 73, 6):
        s = 1 if i else -1
        piv.rotation_euler = (0.15 + 0.12 * math.sin(f * 0.45 + i), s * (0.35 + 0.1 * math.sin(f * 0.3)), 0)
        piv.keyframe_insert('rotation_euler', frame=f)
tobi.kafa_egi(24, 0, 0, 0); tobi.kafa_egi(36, 0.05, -0.12, -0.45); tobi.kafa_egi(72, 0.08, -0.15, -0.5)
tobi.kol(1, 1, 0.5); tobi.kol(1, 40, 1.4); tobi.kol(1, 72, 1.5)
O.yumusat_egriler()

# ------------------------------------------------------------ kamera: yavas itme (KIT kurali: plan icinde yalnizca yavas itme/kayma)
cd = bpy.data.cameras.new('kam'); cd.lens = 42
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new('kam', cd); sc.collection.objects.link(cam); sc.camera = cam
hedef = O.bos('odak', (0.1, 0.3, 0.75)); cd.dof.focus_object = hedef
tr = cam.constraints.new('TRACK_TO'); tr.target = hedef; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
for f, p in ((1, (0.35, -3.6, 1.15)), (72, (0.3, -3.1, 1.08))):
    cam.location = p; cam.keyframe_insert('location', frame=f)
if a.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))

# ------------------------------------------------------------ render
os.makedirs(os.path.dirname(os.path.abspath(a.out)) or '.', exist_ok=True)
if a.still is not None:
    sc.frame_set(a.still)
    sc.render.filepath = os.path.abspath(a.out)
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    print(f'KARE {a.still} {time.time()-t0:.1f} sn -> {a.out}')
else:
    b, e = map(int, a.frames.split('-'))
    for f in range(b, e + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.abspath(a.out.replace('####', f'{f:04d}'))
        if os.path.exists(sc.render.filepath):
            continue
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f'KARE {f} {time.time()-t0:.1f} sn', flush=True)
