# Yaprak Dökümü 1. bölüm "İstifa" (yayın 1 Ocak 2027, 19:00): çizgi stili, dram.
# Reşat Nuri Güntekin'in 1930 tarihli romanından uyarlanmıştır; televizyon dizisinden hiçbir şey içermez.
# Dikey ve yatay iki render: CIZGI_ASPECT=9:16 / 16:9. Kamera dikeyde konuşana gider, yatayda iki/üç kişilik plan.
import os, json, math, random
import numpy as np, cv2
from motor import Karakter as K, Plan, etiket_img, over_paste, _fade, ease
from yardimci import ef_abone

ASPECT = os.environ.get('CIZGI_ASPECT', '9:16')
D = ASPECT == '9:16'
SALON, SALON_N, YAZI, YAZI_N, DIS, PEN = ('yaprak-konak-salon-gunduz.png', 'yaprak-konak-salon-gece.png',
                                         'yaprak-yazihane-gunduz.png', 'yaprak-yazihane-gece.png',
                                         'yaprak-konak-dis.png', 'yaprak-pencere.png')
YER = 1800
KOD = {'A': ('yaprak-alirza', 1000), 'H': ('yaprak-hayriye', 940), 'S': ('yaprak-sevket', 990),
       'Y': ('yaprak-leyla', 900), 'C': ('yaprak-necla', 880), 'F': ('yaprak-fikret', 920),
       'M': ('yaprak-muzaffer', 1000), 'E': ('yaprak-leman', 920)}
KOYU, KAHVE, KIRMIZI = (30, 22, 44), (60, 36, 22), (150, 40, 34)


def kur(s):
    W = s.W
    T = json.load(open(os.path.join(s.dir, 'voice', 'timeline.json')))
    B = T['beats']
    LS, LE = {}, {}
    for w in s.words:
        LS.setdefault(w['line'], w['start']); LE[w['line']] = w['end']
    son = s.dur + .3

    def kis(kod, x, poz='dur', **kw):
        ad, h = KOD[kod]
        return K(ad, poz, x, YER, kw.pop('h', h), konus=s.konus(kod), **kw)

    def yakin(x, t0, t1, z=None, yuz=None, kay=0, dz=.05):
        """Konuşana yakın plan: yüz ekranın yaklaşık %38'inde."""
        z = z or (1.75 if D else 1.3)
        gor = 1920 / z if D else 1080 / (z * 1920 / 2880)
        cy = (yuz or 900) + .12 * gor
        return [(t0, x, cy, z), (t1, x + kay, cy, z * (1 + dz))]

    def genis(x, t0, t1, z=None, cy=None, kay=0, dz=.04):
        z = z or (1.1 if D else 1.0)
        return [(t0, x, cy or 1150, z), (t1, x + kay, cy or 1150, z * (1 + dz))]

    def orta(x, merkez, t0, t1, i):
        """Yatay konuşma planı: konuşan merkeze yakın, karşısındaki de kadrajda; plan plan zoom değişir."""
        return yakin(merkez + (x - merkez) * .55, t0, t1, z=1.5 + (i % 3) * .14, kay=(25 if i % 2 else -25))

    P = []

    # 0) KANCA: ertesi sabahın istifa sahnesi, yazıhane. Ali Rıza sert, Muzaffer şaşkın.
    ax, mx = (1150, 1550) if D else (1000, 1750)
    hk = [kis('A', ax, 'sert'), kis('M', mx)]
    c0 = LS['k2'] - .05
    P.append(Plan(0, c0, YAZI, yakin(ax + (60 if D else 375), 0, c0, z=1.45 if D else 1.35, yuz=860, dz=.08), karakterler=hk))
    P.append(Plan(c0, B['title'][0], YAZI, yakin(mx if D else 1375, c0, B['title'][0], z=1.6 if D else 1.5, yuz=860, dz=.06), karakterler=hk))

    # 1) BAŞLIK: konak dışı, ağır yaklaşma; ortada başlık.
    t_b = B['title'][0]
    P.append(Plan(t_b, LS['n2'] - .05, DIS, [(t_b, 1440, 1000, 1.0 if D else 1.0), (LS['n2'] - .05, 1440, 980, 1.12)],
                  efektler=[lambda o, t, cam: ef_baslik(o, t, t_b, B['title'][1] - .05),
                            lambda o, t, cam: ef_ust_kart(o, t, LS['n1'] - .05, LS['n2'] - .2, 'BİRKAÇ HAFTA ÖNCE')]))

    # 2) Salon, gündüz. Anlatıcı Ali Rıza'yı tanıtır: yalnız, pencerenin önünde, yavaşça yüzüne.
    t2 = LS['n2'] - .05
    P.append(Plan(t2, LS['h1'] - .05, SALON, [(t2, 1440, 1150, 1.15 if D else 1.0), (LS['h1'] - .05, 1440, 1000, 1.7 if D else 1.35)],
                  karakterler=[kis('A', 1440)]))

    # 3) Aile: Hayriye, Ali Rıza, Leyla (dikeyde konuşana kesme).
    hx, ax, yx = (1050, 1440, 1830) if D else (900, 1440, 1980)
    aile = [kis('H', hx), kis('A', ax), kis('Y', yx)]
    sira = ['h1', 'a1', 'y1', 'a2', 'y2', 'h5', 'a13']
    xs = {'H': hx, 'A': ax, 'Y': yx}
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['giris'][0]
        sp = lid[0].upper()
        if D:
            cam = yakin(xs[sp], t0, t1, kay=(-20 if i % 2 else 20))
        else:
            mid = 1440 + (xs[sp] - 1440) * .35
            cam = orta(xs[sp], 1440, t0, t1, i)
        if lid == 'h1' and D: cam = genis(1440, t0, t1, z=1.0, cy=1150, dz=.12)   # açılış: üçü bir arada
        P.append(Plan(t0, t1, SALON, cam, karakterler=aile))

    # 4) Yazıhane, gündüz: Muzaffer hocasını karşılar.
    ax, mx = (1150, 1600) if D else (1050, 1800)
    yaz = [kis('A', ax), kis('M', mx)]
    t0 = B['giris'][0]
    P.append(Plan(t0, LS['m1'] - .05, YAZI, genis((ax + mx) / 2, t0, LS['m1'], z=1.0, cy=1150, kay=40), karakterler=yaz))
    sira = ['m1', 'a3', 'm5', 'a14']
    xs = {'A': ax, 'M': mx}
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['hesap'][0]
        sp = lid[0].upper()
        cam = yakin(xs[sp], t0, t1) if D else orta(xs[sp], (ax + mx) / 2, t0, t1, i)
        P.append(Plan(t0, t1, YAZI, cam, karakterler=yaz))

    # 5) Hesap: Ali Rıza tek başına defterin başında; sonra kapı açılır, Leman girer.
    t0, t1 = B['hesap'][0], B['kapi'][0]
    P.append(Plan(t0, t1, YAZI, [(t0, 560, 1250, 1.6 if D else 1.3), (t1, 600, 1230, 1.75 if D else 1.4)],
                  karakterler=[kis('A', 760, 'uzgun', h=960)]))
    t0, t1 = B['kapi'][0], LS['e1'] - .05
    P.append(Plan(t0, t1, YAZI, [(t0, 1640, 1050, 1.5 if D else 1.2), (t1, 1640, 1080, 1.6 if D else 1.25)],
                  karakterler=[kis('E', 1640, giris=('sag', t0 + .2))]))

    # 6) Leman iş ister; Ali Rıza Muzaffer'e döner.
    ex, ax, mx = (1250, 1640, 2030) if D else (900, 1440, 1980)
    uc = [kis('E', ex), kis('A', ax), kis('M', mx)]
    sira = ['e1', 'a4', 'm2']
    xs = {'E': ex, 'A': ax, 'M': mx}
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['ay'][0]
        sp = lid[0].upper()
        cam = yakin(xs[sp], t0, t1) if D else orta(xs[sp], 1440, t0, t1, i)
        P.append(Plan(t0, t1, YAZI, cam, karakterler=uc))

    # 7) BİR AY SONRA: pencere, yapraklar.
    t0, t1 = B['ay'][0], LS['n3'] - .05
    P.append(Plan(t0, t1, PEN, [(t0, 1440, 960, 1.0), (t1, 1440, 960, 1.08)],
                  efektler=[lambda o, t, cam, a=t0, b=t1: ef_yapraklar(o, t, a - .5, b + .3, n=7, seed=2),
                            lambda o, t, cam, a=t0, b=t1: ef_ust_kart(o, t, a + .1, b, 'BİR AY SONRA', y=.4)]))

    # 8) Leman değişmiş: süslü Leman'a yaklaşma (inci kolye), sonra Ali Rıza sorar.
    ex, ax = (1700, 1250) if D else (1800, 1050)
    t0, t1 = LS['n3'] - .05, LS['a5'] - .05
    lem = kis('E', ex, 'suslu')
    P.append(Plan(t0, t1, YAZI, [(t0, ex, 1150, 1.15 if D else 1.0), (W('inci') - .1, ex, 1040, 1.55 if D else 1.25), (t1, ex, 1000, 1.8 if D else 1.4)],
                  karakterler=[lem]))
    iki = [kis('A', ax, [(0, 'dur'), (W('maaşınla') - .1, 'sert')]), lem]
    xs = {'A': ax, 'E': ex}
    sira = ['a5', 'e2']
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['aksam'][0]
        sp = lid[0].upper()
        cam = yakin(xs[sp], t0, t1) if D else orta(xs[sp], (ax + ex) / 2, t0, t1, i)
        P.append(Plan(t0, t1, YAZI, cam, karakterler=iki))

    # 9) O AKŞAM: boş yazıhane, lamba.
    t0, t1 = B['aksam'][0], B['gordu'][0]
    P.append(Plan(t0, t1, YAZI_N, [(t0, 1700, 1000, 1.1), (t1, 1750, 980, 1.2)],
                  efektler=[lambda o, t, cam, a=t0, b=t1: ef_ust_kart(o, t, a + .1, b, 'O AKŞAM', y=.4)]))

    # 10) Gördü: Ali Rıza geri döner, Leman ve Muzaffer'i baş başa bulur.
    t0, t1 = B['gordu'][0], LS['e3'] - .05
    ax, ex, mx = (900, 1650, 2000) if D else (750, 1650, 2050)
    gece = [kis('E', ex, 'suslu'), kis('M', mx), kis('A', ax, [(0, 'dur'), (LS['a6'], 'uzgun'), (W('yaşama') - .3, 'sert')], giris=('sol', t0 + .2))]
    P.append(Plan(t0, t1, YAZI_N, [(t0, 1825, 1100, 1.35 if D else 1.1), (t0 + .7, 1825, 1100, 1.4 if D else 1.12),
                                    (t1, (ax + ex) / 2 if not D else 1300, 1150, 1.1 if D else 1.0)],
                  karakterler=gece))
    sira = ['e3', 'a6', 'e4', 'a7']
    xs = {'A': ax, 'E': ex}
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else LS['a8'] - .05
        sp = lid[0].upper()
        cam = yakin(xs[sp], t0, t1, dz=.1 if lid == 'a7' else .05) if D else \
            orta(xs[sp], (ax + ex) / 2, t0, t1, i)
        P.append(Plan(t0, t1, YAZI_N, cam, karakterler=gece))

    # 11) ERTESİ SABAH: istifa. Kanca sahnesinin tamamı.
    ax, mx = (1150, 1600) if D else (1000, 1750)
    ist = [kis('A', ax, 'sert'), kis('M', mx)]
    sira = ['a8', 'm3', 'a9', 'm4', 'a10']
    xs = {'A': ax, 'M': mx}
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['cikis'][0]
        sp = lid[0].upper()
        cam = yakin(xs[sp], t0, t1, dz=.08) if D else orta(xs[sp], (ax + mx) / 2, t0, t1, i)
        if lid == 'a10': cam = yakin(ax, t0, t1, z=2.1 if D else 1.6, dz=.05)
        P.append(Plan(t0, t1, YAZI, cam, karakterler=ist))
    t8 = LS['a8'] - .05
    P[-5].efektler.append(lambda o, t, cam: ef_ust_kart(o, t, t8, LS['m3'] - .1, 'ERTESİ SABAH'))
    # çıkış: Ali Rıza kapıdan çıkar (sola yürür), Muzaffer kalır.
    t0, t1 = B['cikis'][0], LS['a11'] - .05
    P.append(Plan(t0, t1, YAZI, genis((ax + mx) / 2, t0, t1, z=1.0, cy=1150, kay=-80),
                  karakterler=[K('yaprak-alirza', 'sert', ax, YER, 1000, yol=[(t0, ax, YER), (t1, ax - 1300, YER)], hareket='nefes'),
                               kis('M', mx)]))

    # 12) Salon, gece: aile sofrada (ayakta), Ali Rıza haberi verir.
    pos = {'F': 620, 'C': 980, 'H': 1300, 'A': 1640, 'Y': 1980, 'S': 2330} if D else \
          {'F': 520, 'C': 860, 'H': 1180, 'A': 1560, 'Y': 1940, 'S': 2340}
    aile = [kis('F', pos['F']), kis('C', pos['C']),
            kis('H', pos['H']),
            kis('A', pos['A'], [(0, 'uzgun'), (LS['a12'] - .05, 'sert'), (LS['h3'] - .05, 'uzgun')]),
            kis('Y', pos['Y']),
            kis('S', pos['S'], giris=('sag', LS['s1'] - .25))]
    t0 = LS['a11'] - .05
    P.append(Plan(t0, B['sessiz'][0], SALON_N, yakin(pos['A'], t0, B['sessiz'][0], dz=.04), karakterler=aile))
    t0, t1 = B['sessiz'][0], LS['h2'] - .05
    P.append(Plan(t0, t1, SALON_N, genis(1440 if not D else pos['A'] - 200, t0, t1, z=1.0, cy=1150, dz=.06), karakterler=aile))
    sira = ['h2', 'y3', 'a12', 'h3', 's1']
    for i, lid in enumerate(sira):
        t0 = LS[lid] - .05
        t1 = (LS[sira[i + 1]] - .05) if i + 1 < len(sira) else B['bakis'][0]
        sp = lid[0].upper()
        if D: cam = yakin(pos[sp], t0, t1, dz=.1 if lid == 'h3' else .05)
        else: cam = orta(pos[sp], 1440, t0, t1, i)
        P.append(Plan(t0, t1, SALON_N, cam, karakterler=aile))
    # bakış: herkes Şevket'e döner (geniş plan, sağa kayar)
    t0, t1 = B['bakis'][0], LS['h4'] - .05
    P.append(Plan(t0, t1, SALON_N, genis(1700 if not D else 2000, t0, t1, z=1.0 if not D else 1.15, cy=1150, kay=80), karakterler=aile))
    for lid, nxt in (('h4', 's2'), ('s2', 'n4')):
        t0, t1 = LS[lid] - .05, LS[nxt] - .05
        sp = lid[0].upper()
        cam = yakin(pos[sp], t0, t1) if D else orta(pos[sp], 1440, t0, t1, 1)
        P.append(Plan(t0, t1, SALON_N, cam, karakterler=aile))
    # n4: geniş plan Şevket'te başlar, Ali Rıza'nın yüzünde biter.
    t0, t1 = LS['n4'] - .05, B['yaprak'][0]
    P.append(Plan(t0, t1, SALON_N, [(t0, pos['S'] - 150, 1150, 1.0 if not D else 1.2), (W('reisi') - .2, pos['A'], 1080, 1.4 if not D else 1.6),
                                    (t1, pos['A'], 1000, 1.8 if not D else 2.1)], karakterler=aile))

    # 13) Son yaprak: pencere, yapraklar düşer; bitiş kartı.
    t0 = B['yaprak'][0]
    P.append(Plan(t0, son, PEN, [(t0, 1440, 960, 1.15), (son, 1440, 980, 1.0)],
                  efektler=[lambda o, t, cam, a=t0: ef_yapraklar(o, t, a, son + 1, n=10, seed=5),
                            lambda o, t, cam: ef_son(o, t, B['end'][0] + .1, son + 1),
                            lambda o, t, cam: ef_abone(o, t, B['end'][0] + 1.2, son + 1, y=.86 if D else .9)]))

    for p in P:  # abone bandı a1 boyunca (plan sınırlarından bağımsız)
        p.efektler.append(lambda o, t, cam: ef_abone(o, t, LS['a1'] + .3, LS['a1'] + 3.6))

    cues = [{'t': round(p.t0, 3), 'type': 'whoosh'} for p in P[1:] if p.bg in (DIS, PEN, YAZI_N) or p.t0 in (B['giris'][0],)]
    return {
        'aspect': ASPECT,
        'planlar': P,
        'sure': son,
        'kapak': {'ust': '', 'dev': 'dürüstlük', 'alt': 'neye mal olur?', 'until': 2.75, 'y': .1 if D else .08},
        'sarsinti': [(W('Doymasın') + .05, 12), (W('yaşama') + .05, 10)],
        'altyazi_gizle': [(B['title'][0], LS['n1'] - .1), (B['end'][0], son + 1)],
        'altyazi_y': .70 if D else .87,
        'cues': cues,
    }


# ------------------------------------------------------------------ ekran efektleri
def ef_baslik(o, t, t0, t1):
    a = _fade(t, t0, t1, .35)
    if a <= 0: return
    H, W = o.shape[:2]; s = W / 1080 if H > W else H / 1080
    u = ease(min(1, (t - t0) / .5))
    for txt, size, yy, zemin in (('YAPRAK DÖKÜMÜ', 112, .40, KAHVE), ('1. Bölüm: İstifa', 66, .50, KIRMIZI),
                                 ("Reşat Nuri Güntekin'in romanından", 42, .575, KOYU)):
        img = etiket_img(txt, int(size * s), (255, 248, 230), zemin)
        over_paste(o, img, W / 2, H * yy + (1 - u) * 40, a)


def ef_ust_kart(o, t, t0, t1, yazi, y=None):
    a = _fade(t, t0, t1, .25)
    if a <= 0: return
    H, W = o.shape[:2]; s = W / 1080 if H > W else H / 1080
    img = etiket_img(yazi, int(64 * s), (255, 248, 230), KOYU)
    k = 1 + .15 * (1 - ease(min(1, (t - t0) / .25)))
    if k > 1.005: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    over_paste(o, img, W / 2, H * (y if y is not None else (.12 if H > W else .1)), a)


def ef_son(o, t, t0, t1):
    a = _fade(t, t0, t1, .35)
    if a <= 0: return
    H, W = o.shape[:2]; s = W / 1080 if H > W else H / 1080
    u = ease(min(1, (t - t0) / .5))
    satirlar = (("Şevket'in maaşı", 72, .30, KOYU), ('bu evi kurtaracak mı?', 72, .37, KOYU),
                ('Bir sonraki bölümde:', 46, .49, KAHVE), ('Evin Yeni Reisi', 76, .56, KIRMIZI),
                ("Reşat Nuri Güntekin'in 1930 tarihli romanından", 34, .68, KOYU)) if H > W else \
               (("Şevket'in maaşı bu evi kurtaracak mı?", 62, .26, KOYU), ('Bir sonraki bölümde:', 44, .42, KAHVE),
                ('Evin Yeni Reisi', 72, .52, KIRMIZI), ("Reşat Nuri Güntekin'in 1930 tarihli romanından", 34, .68, KOYU))
    for i, (txt, size, yy, zemin) in enumerate(satirlar):
        b = min(a, ease(max(0, min(1, (t - t0 - i * .15) / .4))))
        if b <= 0: continue
        img = etiket_img(txt, int(size * s), (255, 248, 230), zemin)
        over_paste(o, img, W / 2, H * yy + (1 - u) * 30, b)


def ef_yapraklar(o, t, t0, t1, n=8, seed=3):
    """Ekranda süzülerek düşen sonbahar yaprakları."""
    a = _fade(t, t0, t1, .4)
    if a <= 0: return
    H, W = o.shape[:2]; s = W / 1080 if H > W else H / 1080
    r = random.Random(seed)
    A = int(255 * a)
    for i in range(n):
        x0 = r.uniform(.05, .95) * W; hiz = r.uniform(.10, .18); ph = r.uniform(0, 1)
        boy = r.uniform(26, 42) * s
        renk = r.choice([(214, 120, 40), (232, 172, 52), (190, 78, 40), (200, 140, 50)])
        u = ((t - t0) * hiz + ph) % 1.0
        y = -80 + u * (H + 160)
        x = x0 + math.sin(t * 1.3 + i * 1.7) * 70 * s
        ang = math.sin(t * 2.1 + i) * 55 + i * 30
        c = (int(x), int(y))
        cv2.ellipse(o, c, (int(boy + 5 * s), int(boy * .5 + 5 * s)), ang, 0, 360, (40, 24, 16, A), -1, cv2.LINE_AA)
        cv2.ellipse(o, c, (int(boy), int(boy * .5)), ang, 0, 360, renk + (A,), -1, cv2.LINE_AA)
        dx, dy = math.cos(math.radians(ang)) * boy, math.sin(math.radians(ang)) * boy
        cv2.line(o, (int(x - dx * .9), int(y - dy * .9)), (int(x + dx * 1.25), int(y + dy * 1.25)), (90, 50, 24, A), max(2, int(3 * s)), cv2.LINE_AA)
