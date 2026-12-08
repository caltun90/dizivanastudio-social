"""Ali Rıza Bey'in Evi, 1. bölüm: İstifa. Kare kurgusu (Dizi House tarzı).

python3 diziler/yaprak/b01/kurgu.py [9:16|16:9] [bas] [bit]
"""
import json
import os
import sys

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(KOK, 'motor'))
from kurgu import Kare, Klip, render, ALTIN, BEYAZ  # noqa: E402

B01 = os.path.dirname(os.path.abspath(__file__))
SES = os.path.join(KOK, 'yumurta', 'stories', 'yaprak-b01')
TL = json.load(open(os.path.join(SES, 'voice', 'timeline.json')))
WORDS = json.load(open(os.path.join(SES, 'voice', 'words.json')))['words']
LS = {l['id']: l['start'] for l in TL['lines']}
B = TL['beats']


def W(kelime, satir):
    for k in WORDS:
        if k['line'] == satir and k['word'].strip('.,!?') == kelime:
            return k['start']
    raise KeyError(kelime)


def K(ad, **kw):
    return Kare(os.path.join(B01, 'kareler', ad + '.png'), **kw)


def V(ad, **kw):
    yol = os.path.join(B01, 'veo', ad + '.mp4')
    return Klip(yol, **kw) if os.path.exists(yol) else None


def kv(ad, **kw):
    """Veo klibi varsa onu, yoksa kareyi kullan."""
    return V(ad) or K(ad, **kw)


ic, dis = dict(z0=1.0, z1=1.09), dict(z0=1.09, z1=1.0)
L = -.12  # konuşmadan hemen önce kes

PLANLAR = [
    (0.0, kv('c01', **ic)),
    (LS['k2'] + L, K('c02', **ic, px=.04)),
    (B['title'][0], kv('t01', **dis)),
    (B['title'][1], K('s01', **ic, py=-.05)),
    (LS['n2'] + L, K('s02', **dis, odak=(.5, .4))),
    (LS['h1'] + L, K('s03', **ic)),
    (LS['a1'] + L, K('s04', **dis, odak=(.5, .4))),
    (LS['y1'] + L, K('s05', **ic, px=.06)),
    (LS['y2'] + L, K('s06', **ic, odak=(.5, .35))),
    (LS['h5'] + L, K('s07', **dis)),
    (LS['a13'] + L, K('s08', z0=1.0, z1=1.14, odak=(.5, .3))),
    (B['giris'][0], K('s09', **ic, py=-.08)),
    (LS['m1'] + L, K('s10', **dis)),
    (LS['a3'] + L, K('s11', **ic, px=.08)),
    (LS['a14'] + L, K('s12', **ic, odak=(.5, .4))),
    (B['kapi'][0], K('s13', **ic, odak=(.5, .4))),
    (LS['a4'] + L, K('s14', **dis)),
    (LS['m2'] + L, K('s15', z0=1.0, z1=1.12, odak=(.5, .35))),
    (B['ay'][0], K('s16', **ic, py=-.06, odak=(.5, .4))),
    (W('Yeni', 'n3') - .1, K('s16b', **ic)),
    (W('inci', 'n3') - .1, K('s17', **dis)),
    (LS['a5'] + L, K('s18', **ic, odak=(.5, .35))),
    (LS['e2'] + L, K('s19', **ic, odak=(.5, .35))),
    (B['aksam'][0], V('s20', hiz=.52, son=1.85) or K('s20', **ic)),
    (LS['e3'] + L, K('s21', **dis)),
    (LS['a6'] + L, K('s22', **ic, odak=(.5, .35))),
    (LS['e4'] + L, K('s23', **ic, odak=(.5, .35))),
    (LS['a7'] + L, K('s24', z0=1.0, z1=1.1, odak=(.5, .45))),
    (LS['a8'] + L, kv('c01', **ic)),
    (LS['m3'] + L, K('c02', **dis)),
    (LS['a9'] + L, K('s24', z0=1.12, z1=1.22, odak=(.5, .42))),
    (LS['m4'] + L, K('s25', **ic, odak=(.5, .4))),
    (LS['a10'] + L, K('s26', z0=1.05, z1=1.15, odak=(.5, .35))),
    (B['cikis'][0] - .15, kv('s27', **ic, py=-.06)),
    (LS['a11'] + L, K('s28', **dis)),
    (LS['h2'] + L, K('s29', **ic, odak=(.5, .4))),
    (LS['y3'] + L, K('s30', **ic, odak=(.5, .35))),
    (LS['a12'] + L, K('s31', **ic, odak=(.5, .35))),
    (LS['h3'] + L, K('s32', z0=1.0, z1=1.12, odak=(.5, .35))),
    (LS['s1'] + L, kv('s33', **ic, odak=(.5, .4))),
    (B['bakis'][0], K('s34', **dis)),
    (LS['h4'] + L, K('s35', **ic, odak=(.5, .35))),
    (LS['s2'] + L, K('s36', **ic)),
    (LS['n4'] + L, kv('s37', **dis)),
    (B['yaprak'][0], kv('s38', z0=1.0, z1=1.12)),
]

E = B['end'][0]
ETIKETLER = [
    (B['title'][0] + .1, B['title'][1] - .05, 'baslik', "ALİ RIZA BEY'İN EVİ", '1. Bölüm: İstifa'),
    (B['title'][1] + .1, LS['n2'] - .2, 'zaman', 'BİRKAÇ HAFTA ÖNCE', .2),
    (LS['n2'] + .2, LS['n2'] + 3.4, 'isim', 'ALİ RIZA BEY', 'eski mutasarrıf, baba'),
    (LS['h1'] + .2, LS['h1'] + 3.4, 'isim', 'HAYRİYE HANIM', 'karısı'),
    (LS['y1'] + .1, LS['y2'] - .2, 'isim', 'LEYLA', 'kızı'),
    (LS['h5'] + .2, LS['a13'] - .2, 'isim', 'FİKRET ve NECLA', 'kızları'),
    (LS['m1'] + .2, LS['m1'] + 3.4, 'isim', 'MUZAFFER BEY', 'eski öğrencisi, tüccar'),
    (B['kapi'][0] + .3, LS['e1'] + 3.0, 'isim', 'LEMAN', 'eski bir dostunun kızı'),
    (B['ay'][0] + .05, LS['n3'] + 1.2, 'zaman', 'BİR AY SONRA', .2),
    (B['aksam'][0] + .05, LS['e3'] - .2, 'zaman', 'O AKŞAM', .2),
    (LS['a8'] - .05, LS['a8'] + 2.2, 'zaman', 'ERTESİ SABAH', .2),
    (LS['a11'] - .05, LS['h2'] - .2, 'zaman', 'EVDE, AKŞAM', .2),
    (LS['s1'] + .3, LS['s1'] + 3.6, 'isim', 'ŞEVKET', 'büyük oğlu, bankacı'),
]

SON = {
    'bas': E,
    'logo': os.path.join(KOK, 'motor', 'logo.webp'),
    'satirlar': [
        ("Şevket'in maaşı", 74, .22, BEYAZ, 'Bold'),
        ('bu evi kurtaracak mı?', 74, .27, BEYAZ, 'Bold'),
        ('Yarın 19.00', 50, .38, ALTIN, 'Bold'),
        ('2. Bölüm: Evin Yeni Reisi', 56, .44, BEYAZ, 'SemiBold'),
        ("Reşat Nuri Güntekin'in 1930 tarihli", 34, .56, BEYAZ, 'Medium'),
        ('romanından uyarlanmıştır', 34, .59, BEYAZ, 'Medium'),
        ('Yapay zekâ ile üretilmiştir', 30, .64, ALTIN, 'Medium'),
    ],
}

KURGU = dict(sure=TL['total'], planlar=PLANLAR, kelimeler=WORDS, etiketler=ETIKETLER, son=SON)

if __name__ == '__main__':
    asp = sys.argv[1] if len(sys.argv) > 1 else '9:16'
    bas = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    bit = float(sys.argv[3]) if len(sys.argv) > 3 else None
    ad = 'dikey' if asp == '9:16' else 'yatay'
    out = os.path.join(B01, 'out')
    os.makedirs(out, exist_ok=True)
    render(KURGU, asp, os.path.join(out, f'b01-{ad}.mp4'), bas, bit, os.path.join(SES, 'audio', 'mix.m4a'))
