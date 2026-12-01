"""orgu3d: Blender (bpy, Cycles) ile amigurumi / tig isi gorunumlu 3B karakter ve sahne kutuphanesi.

Kullanim (headless):
    pip install --break-system-packages bpy          # Python 3.13, ~430 MB
    python3 sahne.py --out out/kare_####.png --frames 1-72 --res 1080x1920 --samples 48

Kurallar:
- Her sey kodla uretilir; disaridan model, doku ya da logo indirilmez.
- Malzemeler tamamen prosedureldir (orgu ilmegi = V deseni + lif gurultusu + sheen tuyu).
- Karakter olculeri dizinin kadro.js LOOK tablosundan gelir (renk, sac, burun, sisman vb.).
"""
import bpy, math, random
from mathutils import Vector

# ---------------------------------------------------------------- yardimcilar

def hex_rgb(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> lineer
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


def temiz_sahne():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def render_ayar(scene, w=1080, h=1920, samples=48, fps=24, motion_blur=True):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.use_light_tree = True
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = 0.4
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_depth = '8'
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.render.film_transparent = False


def _nodes(mat):
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt, nt.nodes, nt.links


def _math(nodes, op, a=None, b=None, links=None, val_b=None):
    m = nodes.new('ShaderNodeMath'); m.operation = op
    if val_b is not None:
        m.inputs[1].default_value = val_b
    return m

# ---------------------------------------------------------------- malzemeler

def mat_iplik(ad, renk, ilmek=26, sira=34, kabarma=0.55, tuy=0.75, renk2=None):
    """Tig isi iplik. Nesne uzayinda halka halka V ilmekleri.
    ilmek: bir turdaki ilmek sayisi, sira: birim yukseklikteki sira sayisi."""
    mat = bpy.data.materials.new(ad)
    nt, N, L = _nodes(mat)
    out = N.new('ShaderNodeOutputMaterial')
    bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value = 0.88
    bs.inputs['Sheen Weight'].default_value = tuy
    bs.inputs['Sheen Roughness'].default_value = 0.45
    bs.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    bs.inputs['Subsurface Weight'].default_value = 0.12
    bs.inputs['Subsurface Radius'].default_value = (0.02, 0.012, 0.008)
    bs.inputs['Specular IOR Level'].default_value = 0.25
    L.new(bs.outputs[0], out.inputs['Surface'])

    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # aci: atan2(y, x) -> [0,1) * ilmek
    at = _math(N, 'ARCTAN2'); L.new(sep.outputs['Y'], at.inputs[0]); L.new(sep.outputs['X'], at.inputs[1])
    u = _math(N, 'MULTIPLY', val_b=ilmek / (2 * math.pi)); L.new(at.outputs[0], u.inputs[0])
    # sira: z * sira
    v = _math(N, 'MULTIPLY', val_b=sira); L.new(sep.outputs['Z'], v.inputs[0])
    # ilmek ici konum: |fract(u) - 0.5|
    fu = _math(N, 'FRACT'); L.new(u.outputs[0], fu.inputs[0])
    cu = _math(N, 'SUBTRACT', val_b=0.5); L.new(fu.outputs[0], cu.inputs[0])
    au = _math(N, 'ABSOLUTE'); L.new(cu.outputs[0], au.inputs[0])
    # V sekli: fract(v + |u| * 0.9)
    vv = _math(N, 'MULTIPLY', val_b=0.9); L.new(au.outputs[0], vv.inputs[0])
    sv = _math(N, 'ADD'); L.new(v.outputs[0], sv.inputs[0]); L.new(vv.outputs[0], sv.inputs[1])
    fv = _math(N, 'FRACT'); L.new(sv.outputs[0], fv.inputs[0])
    # sirt: 1 - |fv-0.5|*2  -> yumusat (sinus)
    cv = _math(N, 'SUBTRACT', val_b=0.5); L.new(fv.outputs[0], cv.inputs[0])
    av = _math(N, 'ABSOLUTE'); L.new(cv.outputs[0], av.inputs[0])
    rv = _math(N, 'MULTIPLY', val_b=-2.0); L.new(av.outputs[0], rv.inputs[0])
    ov = _math(N, 'ADD', val_b=1.0); L.new(rv.outputs[0], ov.inputs[0])
    # ilmek kenari: iki kolu ayiran oluk (|u| kucukken derin)
    ku = _math(N, 'MULTIPLY', val_b=2.0); L.new(au.outputs[0], ku.inputs[0])
    kp = _math(N, 'POWER', val_b=0.35); L.new(ku.outputs[0], kp.inputs[0])
    h1 = _math(N, 'MULTIPLY'); L.new(ov.outputs[0], h1.inputs[0]); L.new(kp.outputs[0], h1.inputs[1])
    sm = _math(N, 'POWER', val_b=0.6); L.new(h1.outputs[0], sm.inputs[0])
    # lif gurultusu
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nzw = _math(N, 'MULTIPLY', val_b=0.18); L.new(nz.outputs['Fac'], nzw.inputs[0])
    hh = _math(N, 'ADD'); L.new(sm.outputs[0], hh.inputs[0]); L.new(nzw.outputs[0], hh.inputs[1])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = kabarma; bump.inputs['Distance'].default_value = 0.012
    L.new(hh.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], bs.inputs['Normal'])
    # renk: oluklar biraz koyu, ilmek ustu biraz acik, ilmekten ilmege hafif ton farki
    c1 = hex_rgb(renk)
    c0 = tuple(max(0, x * 0.42) for x in c1[:3]) + (1,)
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = c1
    L.new(hh.outputs[0], ramp.inputs['Fac'])
    if renk2:  # iki renkli (cizgili) iplik: sira bazli
        fl = _math(N, 'FLOOR'); L.new(v.outputs[0], fl.inputs[0])
        md = _math(N, 'MODULO', val_b=4.0); L.new(fl.outputs[0], md.inputs[0])
        gt = _math(N, 'GREATER_THAN', val_b=1.5); L.new(md.outputs[0], gt.inputs[0])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        L.new(gt.outputs[0], mix.inputs['Factor'])
        L.new(ramp.outputs['Color'], mix.inputs['A'])
        c2 = hex_rgb(renk2)
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        L.new(ramp.outputs['Color'], mul.inputs['A']); mul.inputs['B'].default_value = (c2[0] / max(c1[0], .05), c2[1] / max(c1[1], .05), c2[2] / max(c1[2], .05), 1)
        L.new(mul.outputs['Result'], mix.inputs['B'])
        L.new(mix.outputs['Result'], bs.inputs['Base Color'])
    else:
        L.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Subsurface Radius'].default_value = tuple(0.02 * x / max(c1[:3]) for x in c1[:3])
    return mat


def mat_kece(ad, renk, rough=0.95):
    """Kece (yanak, kravat, agiz parcasi): duz ama tuylu."""
    mat = bpy.data.materials.new(ad)
    nt, N, L = _nodes(mat)
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = hex_rgb(renk)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Sheen Weight'].default_value = 1.0
    bs.inputs['Sheen Roughness'].default_value = 0.3
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; nz.inputs['Detail'].default_value = 8
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs[0], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface'])
    return mat


def mat_parlak(ad, renk, rough=0.08):
    """Guvenlik gozu / dugme: parlak plastik."""
    mat = bpy.data.materials.new(ad)
    nt, N, L = _nodes(mat)
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = hex_rgb(renk)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Coat Weight'].default_value = 1.0
    bs.inputs['Coat Roughness'].default_value = 0.03
    L.new(bs.outputs[0], out.inputs['Surface'])
    return mat


def mat_duz(ad, renk, rough=0.6, metal=0.0, desen=None, olcek=8.0):
    """Dekor malzemesi. desen: None | 'ahsap' | 'kumas' | 'duvar'."""
    mat = bpy.data.materials.new(ad)
    nt, N, L = _nodes(mat)
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    c = hex_rgb(renk)
    L.new(bs.outputs[0], out.inputs['Surface'])
    if desen is None:
        bs.inputs['Base Color'].default_value = c
        return mat
    tc = N.new('ShaderNodeTexCoord')
    if desen == 'ahsap':
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, olcek, 1)
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs['Scale'].default_value = 2.0; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 4
        L.new(mp.outputs[0], wv.inputs['Vector'])
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.2
        br.inputs['Mortar Size'].default_value = 0.004; br.inputs['Mortar Smooth'].default_value = 0.3
        L.new(tc.outputs['Object'], br.inputs['Vector'])
        br.inputs['Color1'].default_value = c
        br.inputs['Color2'].default_value = tuple(x * 0.8 for x in c[:3]) + (1,)
        br.inputs['Mortar'].default_value = tuple(x * 0.35 for x in c[:3]) + (1,)
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
        L.new(br.outputs['Color'], mx.inputs['A']); L.new(wv.outputs['Color'], mx.inputs['B'])
        L.new(mx.outputs['Result'], bs.inputs['Base Color'])
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.2
        L.new(br.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs[0], bs.inputs['Normal'])
    elif desen in ('kumas', 'duvar'):
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60 if desen == 'kumas' else 14
        nz.inputs['Detail'].default_value = 10
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = tuple(x * 0.82 for x in c[:3]) + (1,)
        ramp.color_ramp.elements[1].color = c
        L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], bs.inputs['Base Color'])
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.15 if desen == 'duvar' else 0.3
        L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs[0], bs.inputs['Normal'])
    return mat


def mat_isik(ad, renk, guc=6.0):
    mat = bpy.data.materials.new(ad)
    nt, N, L = _nodes(mat)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hex_rgb(renk); em.inputs['Strength'].default_value = guc
    L.new(em.outputs[0], out.inputs['Surface'])
    return mat

# ---------------------------------------------------------------- geometri

def _smooth(obj, lvl=2):
    for p in obj.data.polygons:
        p.use_smooth = True
    if lvl:
        m = obj.modifiers.new('sub', 'SUBSURF'); m.levels = lvl; m.render_levels = lvl
    return obj


def kure(ad, r=1.0, olcek=(1, 1, 1), konum=(0, 0, 0), mat=None, parent=None, seg=32, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=konum)
    o = bpy.context.active_object; o.name = ad; o.scale = olcek
    _smooth(o, sub)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o


def kapsul(ad, r, boy, konum=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Yerel Z ekseni boyunca kapsul (kol, bacak, anten). Taban ucu konumdadir, boy toplam uzunluk."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = ad
    uzat = max(0.0, boy - 2 * r)
    # ekvatora halka ekleyip ust yariyi yukari tasi
    for vtx in o.data.vertices:
        if vtx.co.z > 1e-5:
            vtx.co.z += uzat
        vtx.co.z += r
    _smooth(o, 1)
    o.location = konum; o.rotation_euler = rot
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o


def bos(ad, konum=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(ad, None); bpy.context.collection.objects.link(o)
    o.location = konum
    if parent: o.parent = parent
    return o


def egri_tel(ad, noktalar, kalinlik=0.012, mat=None, parent=None):
    """Nakis ipligi (agiz, kas) icin kalin egri."""
    cu = bpy.data.curves.new(ad, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = kalinlik; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(noktalar) - 1)
    for p, c in zip(sp.points, noktalar):
        p.co = (*c, 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(noktalar))
    o = bpy.data.objects.new(ad, cu); bpy.context.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- karakter

class Karakter:
    """Amigurumi karakter. LOOK: {yarn, hair:{style,color}, fat, cloth, nose:{size,color}, antenna, tie, bigEyes, lashes, scarf, mustache, glasses, headR, height}"""

    def __init__(self, ad, look, konum=(0, 0, 0)):
        self.ad = ad; self.look = look
        h = look.get('height', 1.6) / 1.6
        self.kok = bos(f'{ad}_kok', konum)
        self.govde_pivot = bos(f'{ad}_govde', (0, 0, 0.42 * h), self.kok)
        yarn = look.get('yarn', '#f2b43c')
        m_iplik = mat_iplik(f'{ad}_iplik', yarn, ilmek=30, sira=36)
        m_iplik_ince = mat_iplik(f'{ad}_iplik_i', yarn, ilmek=14, sira=40)
        fat = look.get('fat', False)
        gw = 0.36 if fat else 0.27
        cloth = look.get('cloth')
        m_govde = mat_iplik(f'{ad}_giysi', cloth, ilmek=34, sira=36) if cloth else m_iplik
        self.govde = kure(f'{ad}_govdeK', 1, (gw, gw * 0.9, 0.36 * h), (0, 0, 0.0), m_govde, self.govde_pivot)
        # kafa
        hr = look.get('headR', 150) / 150 * 0.33
        self.kafa_pivot = bos(f'{ad}_kafa', (0, 0, 0.30 * h + hr * 0.75), self.govde_pivot)
        self.kafa = kure(f'{ad}_kafaK', hr, (1.0, 0.94, 0.92), (0, 0, 0), m_iplik, self.kafa_pivot)
        self.hr = hr
        # gozler (guvenlik gozu)
        m_goz = mat_parlak(f'{ad}_goz', '#120d10')
        gr = hr * (0.17 if look.get('bigEyes') else 0.14)
        self.gozler = []
        for s in (-1, 1):
            g = kure(f'{ad}_goz{s}', gr, (1, 0.55, 1.05), (s * hr * 0.36, -hr * 0.86, hr * 0.08), m_goz, self.kafa_pivot, 24, 1)
            self.gozler.append(g)
            if look.get('bigEyes'):  # beyaz kece halka
                k = kure(f'{ad}_gozbeyaz{s}', gr * 1.45, (1, 0.25, 1.1), (s * hr * 0.36, -hr * 0.80, hr * 0.08), mat_kece(f'{ad}_beyaz{s}', '#f4efe4'), self.kafa_pivot, 24, 1)
            if look.get('lashes'):
                m_k = mat_kece(f'{ad}_kirpik', '#1a1216')
                for j in range(3):
                    a = math.radians(40 + j * 25) * s
                    x0 = s * hr * 0.36 + math.sin(a) * gr * 1.1
                    egri_tel(f'{ad}_kirpik{s}{j}', [(x0, -hr * 0.9, hr * 0.08 + gr), (x0 + s * gr * 0.4, -hr * 0.92, hr * 0.08 + gr * 1.7)], 0.004, m_k, self.kafa_pivot)
        # goz kapaklari (kirpma icin): iplik renginde yassi kure, varsayilan yukari
        self.kapaklar = []
        for s in (-1, 1):
            kp = kure(f'{ad}_kapak{s}', gr * 1.25, (1.05, 0.7, 0.05), (s * hr * 0.36, -hr * 0.88, hr * 0.08 + gr * 1.35), m_iplik, self.kafa_pivot, 24, 1)
            self.kapaklar.append(kp)
        # yanaklar
        m_yanak = mat_kece(f'{ad}_yanak', '#f08aa0')
        for s in (-1, 1):
            kure(f'{ad}_yanak{s}', hr * 0.13, (1.2, 0.25, 0.8), (s * hr * 0.6, -hr * 0.72, -hr * 0.2), m_yanak, self.kafa_pivot, 24, 1)
        # agiz (nakis)
        m_nakis = mat_kece(f'{ad}_nakis', '#2a1a22')
        self.agiz = egri_tel(f'{ad}_agiz', [(-hr * 0.16, -hr * 0.89, -hr * 0.22), (0, -hr * 0.93, -hr * 0.32), (hr * 0.16, -hr * 0.89, -hr * 0.22)], 0.011, m_nakis, self.kafa_pivot)
        # burun
        nose = look.get('nose')
        if nose:
            nr = hr * 0.16 * nose.get('size', 1.0)
            kure(f'{ad}_burun', nr, (1.15, 0.9, 0.95), (0, -hr * 0.98, -hr * 0.06), mat_iplik(f'{ad}_burunM', nose.get('color', yarn), 16, 40), self.kafa_pivot)
        if look.get('mustache'):
            m_b = mat_kece(f'{ad}_biyik', look['mustache'])
            for s in (-1, 1):
                kure(f'{ad}_biyik{s}', hr * 0.16, (1.4, 0.45, 0.45), (s * hr * 0.17, -hr * 0.93, -hr * 0.2), m_b, self.kafa_pivot, 24, 1).rotation_euler = (0, s * 0.35, 0)
        if look.get('glasses'):
            m_c = mat_parlak(f'{ad}_cerceve', '#2a2a30', 0.25)
            for s in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=gr * 2.1, minor_radius=gr * 0.22, location=(s * hr * 0.36, -hr * 0.97, hr * 0.08), rotation=(math.pi / 2, 0, 0))
                t = bpy.context.active_object; t.parent = self.kafa_pivot; t.data.materials.append(m_c); _smooth(t, 1)
        # sac
        hair = look.get('hair')
        if hair:
            m_sac = mat_iplik(f'{ad}_sac', hair.get('color', '#3a2a24'), 40, 60, kabarma=0.8)
            if hair.get('style') == 'uzun':
                kure(f'{ad}_sac1', hr * 1.06, (1, 1, 0.8), (0, hr * 0.06, hr * 0.18), m_sac, self.kafa_pivot)
                for s in (-1, 1):
                    kapsul(f'{ad}_sacyan{s}', hr * 0.3, hr * 1.25, (s * hr * 0.72, hr * 0.05, -hr * 0.95), (0, s * -0.08, 0), m_sac, self.kafa_pivot)
                kure(f'{ad}_kakul', hr * 0.9, (1.0, 0.35, 0.28), (0, -hr * 0.55, hr * 0.62), m_sac, self.kafa_pivot)
            else:
                kure(f'{ad}_sac1', hr * 1.05, (1, 1.0, 0.55), (0, hr * 0.08, hr * 0.32), m_sac, self.kafa_pivot)
                kure(f'{ad}_perce', hr * 0.55, (1.2, 0.4, 0.35), (hr * 0.15, -hr * 0.68, hr * 0.55), m_sac, self.kafa_pivot)
        # anten
        if look.get('antenna'):
            m_pom = mat_iplik(f'{ad}_pom', look['antenna'], 12, 50, kabarma=1.2, tuy=1.0)
            self.antenler = []
            for s in (-1, 1):
                piv = bos(f'{ad}_antenP{s}', (s * hr * 0.32, 0, hr * 0.8), self.kafa_pivot)
                piv.rotation_euler = (0.15, s * 0.35, 0)
                kapsul(f'{ad}_anten{s}', hr * 0.05, hr * 0.7, (0, 0, 0), (0, 0, 0), m_iplik_ince, piv)
                kure(f'{ad}_pomp{s}', hr * 0.15, (1, 1, 1), (0, 0, hr * 0.78), m_pom, piv)
                self.antenler.append(piv)
        # atki / kravat
        if look.get('scarf'):
            bpy.ops.mesh.primitive_torus_add(major_radius=hr * 0.72, minor_radius=hr * 0.16, location=(0, 0, 0.30 * h))
            t = bpy.context.active_object; t.scale = (1, 0.9, 0.8); t.parent = self.govde_pivot
            t.data.materials.append(mat_iplik(f'{ad}_atki', look['scarf'], 40, 30, renk2='#f6f0e2')); _smooth(t, 1)
        if look.get('tie'):
            m_t = mat_kece(f'{ad}_kravat', look['tie'])
            k = kure(f'{ad}_kravat', hr * 0.16, (0.8, 0.3, 1.9), (0, -gw * 0.86, 0.12 * h), m_t, self.govde_pivot, 24, 1)
            kure(f'{ad}_dugum', hr * 0.12, (1.0, 0.5, 0.8), (0, -gw * 0.8, 0.26 * h), m_t, self.govde_pivot, 24, 1)
        # kollar
        self.kollar = []
        for s in (-1, 1):
            piv = bos(f'{ad}_kolP{s}', (s * gw * 0.9, 0, 0.17 * h), self.govde_pivot)
            piv.rotation_euler = (0, math.pi - s * 0.32, 0)
            kapsul(f'{ad}_kol{s}', 0.07, 0.36 * h, (0, 0, 0), (0, 0, 0), m_iplik_ince, piv)
            kure(f'{ad}_el{s}', 0.085, (1, 0.85, 1), (0, 0, 0.36 * h), m_iplik, piv)
            self.kollar.append(piv)
        # bacaklar
        self.bacaklar = []
        for s in (-1, 1):
            piv = bos(f'{ad}_bacakP{s}', (s * gw * 0.45, 0, -0.22 * h), self.govde_pivot)
            piv.rotation_euler = (0, math.pi, 0)
            kapsul(f'{ad}_bacak{s}', 0.075, 0.24 * h, (0, 0, 0), (0, 0, 0), m_iplik_ince, piv)
            kure(f'{ad}_ayak{s}', 0.09, (1, 1.35, 0.6), (0, -0.03, 0.25 * h), m_iplik, piv)
            self.bacaklar.append(piv)

    # ----------------------------------------------------- animasyon yardimcilari
    def anahtar(self, obj, yol, kare, deger):
        setattr(obj, yol, deger) if not isinstance(deger, tuple) else setattr(obj, yol, deger)
        obj.keyframe_insert(data_path=yol, frame=kare)

    def nefes(self, bas, son, periyot=36, genlik=0.025):
        for f in range(bas, son + 1, periyot // 4):
            t = (f - bas) / periyot * 2 * math.pi
            k = 1 + genlik * math.sin(t)
            self.govde_pivot.scale = (1 / math.sqrt(k), 1 / math.sqrt(k), k)
            self.govde_pivot.keyframe_insert('scale', frame=f)

    def kirp(self, kare, sure=4):
        for kp in self.kapaklar:
            z0 = kp.location.z; dz = -(kp.scale.x * 0)  # konum sabit, olcek ile kapat
            for f, sy in ((kare - 1, 0.05), (kare + sure // 2, 0.95), (kare + sure, 0.05)):
                kp.scale = (kp.scale.x, kp.scale.y, sy)
                kp.keyframe_insert('scale', frame=f)

    def kafa_egi(self, kare, rx=0.0, ry=0.0, rz=0.0):
        self.kafa_pivot.rotation_euler = (rx, ry, rz)
        self.kafa_pivot.keyframe_insert('rotation_euler', frame=kare)

    def kol(self, taraf, kare, aci):
        """taraf -1 sol, 1 sag; aci: 0 asagi, pi/2 yana, pi yukari (yerel Y donusu)"""
        i = 0 if taraf < 0 else 1
        p = self.kollar[i]
        p.rotation_euler = (0, math.pi - taraf * aci, 0)
        p.keyframe_insert('rotation_euler', frame=kare)

    def zipla(self, kare, yuk=0.18, sure=12):
        k = self.kok
        z0 = k.location.z
        for f, z, sq in ((kare, z0, 1.0), (kare + 2, z0, 0.86), (kare + sure // 2, z0 + yuk, 1.08), (kare + sure - 2, z0, 0.9), (kare + sure, z0, 1.0)):
            k.location.z = z; k.keyframe_insert('location', index=2, frame=f)
            k.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); k.keyframe_insert('scale', frame=f)


def yumusat_egriler():
    for a in bpy.data.actions:
        try:
            for fc in a.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'
        except AttributeError:  # Blender 5: katmanli eylemler
            for layer in a.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = 'BEZIER'
