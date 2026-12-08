"""Kare kurgu motoru: cümle başına sinematik kare, yavaş zoom, isim/zaman etiketleri,
kelime vurgulu altyazı, Veo klipleri, final kartı. Dikey 1080x1920 ve yatay 1920x1080 (bulanık kenarlı).

Kullanım: bölüm betiği bir KURGU sözlüğü kurar ve render(KURGU, aspect, cikti) çağırır.
"""
import math
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
LORA = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
ALTIN = (242, 193, 78)
BEYAZ = (250, 246, 238)
KOYU = (20, 14, 10)


def font(size, agirlik='Bold'):
    f = ImageFont.truetype(LORA, size)
    f.set_variation_by_name(agirlik)
    return f


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- görüntü kaynakları

class Kare:
    """Durağan kare: Ken Burns (zoom + kayma)."""

    def __init__(self, yol, z0=1.0, z1=1.08, px=0.0, py=0.0, odak=(0.5, 0.45)):
        im = cv2.imread(yol, cv2.IMREAD_COLOR)
        self.im = im
        self.z0, self.z1, self.px, self.py, self.odak = z0, z1, px, py, odak

    def kare(self, u, sure, W, H):
        h, w = self.im.shape[:2]
        taban = max(W / w, H / h)
        z = taban * (self.z0 + (self.z1 - self.z0) * ease(u))
        fx, fy = self.odak
        cx = w * (fx + self.px * (u - .5))
        cy = h * (fy + self.py * (u - .5))
        # kadraj taşmasın
        yw, yh = W / z / 2, H / z / 2
        cx = min(max(cx, yw), w - yw)
        cy = min(max(cy, yh), h - yh)
        M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
        return cv2.warpAffine(self.im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Klip:
    """Veo klibi: baştan (bas saniyesinden) oynar, biterse son karede kalır."""

    def __init__(self, yol, bas=0.0, z=1.0, hiz=1.0, son=None):
        self.hiz, self.son = hiz, son
        cap = cv2.VideoCapture(yol)
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 24
        self.kareler = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            self.kareler.append(f)
        cap.release()
        self.bas, self.z = bas, z
        h, w = self.kareler[0].shape[:2]
        # Veo filigranı sağ altta: hafif yakınlaştırarak kenarları kırp
        self.w, self.h = w, h

    def kare(self, u, sure, W, H):
        t = self.bas + u * sure * self.hiz
        if self.son is not None:
            t = min(t, self.son)
        f = self.kareler[min(int(t * self.fps), len(self.kareler) - 1)]
        h, w = f.shape[:2]
        z = max(W / w, H / h) * self.z
        M = np.float32([[z, 0, W / 2 - z * w / 2], [0, z, H / 2 - z * h / 2]])
        return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- yazı katmanları

def rgba_metin_katmani(W, H, cizim):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cizim(ImageDraw.Draw(im), im)
    a = np.asarray(im)
    ys, xs = np.nonzero(a[:, :, 3])
    if len(ys) == 0:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    parca = a[y0:y1, x0:x1].astype(np.float32)
    rgb = parca[:, :, 2::-1].copy()  # RGBA -> BGR
    al = parca[:, :, 3:4] / 255.0
    return (x0, y0, rgb, al)


def bindir(img, kat, alfa=1.0):
    if kat is None or alfa <= 0:
        return
    x0, y0, rgb, al = kat
    h, w = rgb.shape[:2]
    H, W = img.shape[:2]
    if x0 >= W or y0 >= H:
        return
    h, w = min(h, H - y0), min(w, W - x0)
    bol = img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    a = al[:h, :w] * alfa
    img[y0:y0 + h, x0:x0 + w] = (bol * (1 - a) + rgb[:h, :w] * a).astype(np.uint8)


def golgeli(d, xy, metin, f, renk, golge=7, anchor='la'):
    x, y = xy
    d.text((x, y + 3), metin, font=f, fill=(0, 0, 0, 170), anchor=anchor, stroke_width=golge, stroke_fill=(0, 0, 0, 120))
    d.text((x, y), metin, font=f, fill=renk + (255,), anchor=anchor, stroke_width=3, stroke_fill=KOYU + (255,))


class Altyazi:
    """Kelime zamanlı altyazı: en fazla 2 satırlık parçalar, o anki kelime altın."""

    def __init__(self, kelimeler, W, H, boyut, y, maks_kar=22):
        self.W, self.H, self.y, self.maks = W, H, y, maks_kar
        self.f = font(boyut)
        self.boyut = boyut
        self.parcalar = []  # (bas, bit, [kelime,...])
        satir = {}
        for k in kelimeler:
            satir.setdefault(k['line'], []).append(k)
        for ks in satir.values():
            grup, uz = [], 0
            for k in ks:
                yeni = uz + len(k['word']) + (1 if grup else 0)
                cumle_sonu = grup and grup[-1]['word'][-1:] in '.!?' and uz >= 10
                if grup and (yeni > 2 * self.maks or cumle_sonu):
                    self.parcalar.append(grup)
                    grup, yeni = [], len(k['word'])
                grup.append(k)
                uz = yeni
            if grup:
                self.parcalar.append(grup)
        self.parcalar.sort(key=lambda g: g[0]['start'])
        self.onbellek = {}

    def _satirla(self, grup):
        satirlar, cur = [], []
        for k in grup:
            dene = ' '.join(x['word'] for x in cur + [k])
            if cur and len(dene) > self.maks:
                satirlar.append(cur)
                cur = []
            cur.append(k)
        satirlar.append(cur)
        return satirlar

    def katman(self, t):
        for gi, g in enumerate(self.parcalar):
            bas = g[0]['start'] - .08
            sonraki = self.parcalar[gi + 1][0]['start'] - .08 if gi + 1 < len(self.parcalar) else 1e9
            bit = min(g[-1]['end'] + .45, sonraki)
            if bas <= t < bit:
                aktif = -1
                for i, k in enumerate(g):
                    if t >= k['start'] - .05:
                        aktif = i
                anahtar = (gi, aktif)
                if anahtar not in self.onbellek:
                    self.onbellek[anahtar] = self._ciz(g, aktif)
                return self.onbellek[anahtar], min(1.0, (t - bas) / .12)
        return None, 0

    def _ciz(self, g, aktif):
        satirlar = self._satirla(g)
        sira = {id(k): i for i, k in enumerate(g)}
        bosluk = self.f.getlength(' ')
        lh = int(self.boyut * 1.28)

        def c(d, im):
            for si, s in enumerate(satirlar):
                gen = sum(self.f.getlength(k['word']) for k in s) + bosluk * (len(s) - 1)
                x = (self.W - gen) / 2
                y = self.y + si * lh
                for k in s:
                    renk = ALTIN if sira[id(k)] == aktif else BEYAZ
                    golgeli(d, (x, y), k['word'], self.f, renk)
                    x += self.f.getlength(k['word']) + bosluk
        return rgba_metin_katmani(self.W, self.H, c)


def isim_etiketi(W, H, isim, rol, olcek, x=None):
    f1, f2 = font(int(70 * olcek)), font(int(40 * olcek), 'Medium')
    x = int(W * .06) if x is None else x
    y = int(H * .12)
    p = int(26 * olcek)

    def c(d, im):
        gen = max(f1.getlength(isim), f2.getlength(rol))
        d.rounded_rectangle([x, y - p, x + gen + 3 * p, y + int(132 * olcek) + p], radius=int(16 * olcek), fill=(12, 8, 6, 150))
        d.rectangle([x, y - p, x + int(9 * olcek), y + int(132 * olcek) + p], fill=ALTIN + (255,))
        d.text((x + 2 * p, y), isim, font=f1, fill=BEYAZ + (255,))
        d.text((x + 2 * p, y + int(88 * olcek)), rol, font=f2, fill=ALTIN + (255,))
    return rgba_metin_katmani(W, H, c)


def zaman_etiketi(W, H, metin, olcek, y=.2):
    f = font(int(54 * olcek))
    harfli = ' '.join(metin)  # harf aralığı

    def c(d, im):
        gen = f.getlength(harfli)
        yy = int(H * y)
        cz0 = gen / 2 + 120 * olcek
        d.rounded_rectangle([W / 2 - cz0, yy - 56 * olcek, W / 2 + cz0, yy + 56 * olcek], radius=int(14 * olcek), fill=(12, 8, 6, 140))
        golgeli(d, (W / 2, yy), harfli, f, BEYAZ, anchor='mm')
        cz = int(70 * olcek)
        for s in (-1, 1):
            x0 = W / 2 + s * (gen / 2 + 24 * olcek)
            d.line([x0, yy, x0 + s * cz, yy], fill=ALTIN + (255,), width=max(2, int(3 * olcek)))
    return rgba_metin_katmani(W, H, c)


def baslik_karti(W, H, baslik, alt, olcek):
    f1, f2 = font(int(96 * olcek)), font(int(50 * olcek), 'Medium')

    def c(d, im):
        yy = int(H * .42)
        golgeli(d, (W / 2, yy), baslik, f1, BEYAZ, golge=9, anchor='mm')
        d.line([W / 2 - 160 * olcek, yy + 78 * olcek, W / 2 + 160 * olcek, yy + 78 * olcek], fill=ALTIN + (255,), width=int(4 * olcek))
        golgeli(d, (W / 2, yy + 140 * olcek), alt, f2, ALTIN, golge=6, anchor='mm')
    return rgba_metin_katmani(W, H, c)


def son_kart(W, H, satirlar, olcek, logo=None):
    """satirlar: [(metin, boyut, y_oran, renk, agirlik)]"""
    def c(d, im):
        for metin, boyut, yo, renk, ag in satirlar:
            f = font(int(boyut * olcek), ag)
            golgeli(d, (W / 2, int(H * yo)), metin, f, renk, golge=6, anchor='mm')
        if logo:
            lg = Image.open(logo).convert('RGBA')
            s = int(130 * olcek)
            lg = lg.resize((s, s))
            im.alpha_composite(lg, (int(W / 2 - s / 2), int(H * .80 - s / 2)))
            f = font(int(40 * olcek))
            bx0, by = W / 2 - 170 * olcek, H * .80 + s / 2 + 20 * olcek
            d.rounded_rectangle([bx0, by, W / 2 + 170 * olcek, by + 74 * olcek], radius=int(14 * olcek), fill=(204, 30, 30, 255))
            d.text((W / 2, by + 37 * olcek), 'ABONE OL', font=f, fill=(255, 255, 255, 255), anchor='mm')
    return rgba_metin_katmani(W, H, c)


# ---------------------------------------------------------------- vinyet

def vinyet(W, H, guc=.38):
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    m = 1 - guc * np.clip(r - .55, 0, 1) ** 1.6
    alt = np.clip((y - H * .62) / (H * .38), 0, 1)  # altyazı için alt kararma
    m = m * (1 - .45 * alt ** 1.3)
    return m[:, :, None].astype(np.float32)


# ---------------------------------------------------------------- render

def render(K, aspect, cikti, bas=0.0, bit=None, ses=None):
    dikey = aspect == '9:16'
    W, H = (1080, 1920) if dikey else (1920, 1080)
    PW, PH = (W, H) if dikey else (608, 1080)  # resim alanı
    olcek = 1.0 if dikey else .82
    toplam = K['sure'] if bit is None else bit
    planlar = K['planlar']  # [(bas, kaynak, ayar)] sıralı
    gecis = 6 / FPS

    alt = Altyazi(K['kelimeler'], W, H, 66 if dikey else 54, int(H * (.72 if dikey else .80)), 22 if dikey else 40)
    etiketler = []
    for (t0, t1, tur, a, b) in K['etiketler']:
        if tur == 'isim':
            kat = isim_etiketi(W, H, a, b, olcek)
        elif tur == 'zaman':
            kat = zaman_etiketi(W, H, a, olcek, y=b or .2)
        elif tur == 'baslik':
            kat = baslik_karti(W, H, a, b, olcek)
        etiketler.append((t0, t1, kat))
    sk = K['son']
    son = son_kart(W, H, sk['satirlar'], olcek, sk.get('logo'))
    vin = vinyet(W, H)
    vin_p = vinyet(PW, PH, .3) if not dikey else None

    def resim(t):
        i = max(j for j, p in enumerate(planlar) if p[0] <= t)
        p0 = planlar[i][0]
        p1 = planlar[i + 1][0] if i + 1 < len(planlar) else toplam
        src = planlar[i][1]
        f = src.kare((t - p0) / max(p1 - p0, .01), p1 - p0, PW, PH)
        # yumuşak geçiş: yeni planın ilk 6 karesinde öncekiyle karış
        if i > 0 and t - p0 < gecis:
            q0 = planlar[i - 1][0]
            onceki = planlar[i - 1][1].kare(min(1.0, (t - q0) / max(p0 - q0, .01)), p0 - q0, PW, PH)
            a = ease((t - p0) / gecis)
            f = cv2.addWeighted(f, a, onceki, 1 - a, 0)
        return f

    def tuval(p):
        if dikey:
            return p
        kucuk = cv2.resize(p, (PW // 8, PH // 8))
        h, w = kucuk.shape[:2]
        z = W / 8 / w
        kucuk = cv2.resize(kucuk, (int(w * z), int(h * z)))
        oy = (kucuk.shape[0] - H // 8) // 2
        kucuk = kucuk[oy:oy + H // 8]
        bg = cv2.GaussianBlur(kucuk, (0, 0), 6)
        bg = cv2.resize(bg, (W, H))
        bg = (bg * .45).astype(np.uint8)
        x0 = (W - PW) // 2
        bg[:, x0:x0 + PW] = (p * vin_p).astype(np.uint8)
        return bg

    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if ses:
        cmd += ['-ss', str(bas), '-i', ses, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', cikti]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(bas * FPS), int(toplam * FPS)
    for n in range(n0, n1):
        t = n / FPS
        img = tuval(resim(t))
        img = (img * vin).astype(np.uint8)
        es, sb = sk['bas'], toplam
        if t >= es:
            u = ease((t - es) / .6)
            karart = (img * (1 - .55 * u)).astype(np.uint8)
            img = cv2.GaussianBlur(karart, (0, 0), 1 + 8 * u) if u > 0 else karart
            bindir(img, son, u)
        else:
            kat, a = alt.katman(t)
            bindir(img, kat, a)
        for (t0, t1, kat) in etiketler:
            if t0 <= t < t1:
                a = min(ease((t - t0) / .35), ease((t1 - t) / .35))
                bindir(img, kat, a)
        pr.stdin.write(img.tobytes())
    pr.stdin.close()
    pr.wait()
