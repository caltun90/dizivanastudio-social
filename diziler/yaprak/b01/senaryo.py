"""Yaprak Dokumu, 1. Bolum: Istifa. Yapi: sondan bir an + geri donus.
Tek soru: Durust bir adam, ailesini durustlukle doyurabilir mi?
Kaynak: yalnizca Resat Nuri Guntekin'in romani (1930). Televizyon dizisinden hicbir sey yok (diziler/yaprak/DIZI.md bolum 0).
Olaylar: Ali Riza Bey eski ogrencisi Muzaffer'in sirketine girer, Leman'i ise sokar, Leman'in patronla iliskisini gorur, istifa eder;
evin yuku Sevket'in banka maasina kalir.
Konusanlar: A Ali Riza, H Hayriye, S Sevket, Y Leyla, M Muzaffer, E Leman, N anlatici.
"""
import numpy as np

TITLE = "ALİ RIZA BEY'İN EVİ"
EP = '1. BÖLÜM'
EP_NAME = 'İstifa'

SEQ = [
    # 1 KANCA (yazıhane, sabah): istifa mektubu masaya
    ('scene', 1),
    ('line', 'k1', 'A', 'Bu istifamdır, Muzaffer Bey!', ['istifamdır,'], 0.2),
    ('line', 'k2', 'M', 'Bir kız yüzünden mi, hocam?!', ['kız'], 0.3),
    ('beat', 'title', 2.5),
    # 2 KONAK, sabah, birkaç hafta önce: borçlar, yeni iş
    ('scene', 2),
    ('line', 'n1', 'N', 'Birkaç hafta önce. Bağlarbaşı, eski bir konak.', ['Birkaç', 'hafta', 'önce.'], 0.3),
    ('line', 'n2', 'N', 'Ali Rıza Bey ömrü boyunca rüşvet almamış, doğruluğu yüzünden memuriyeti bırakmıştı.', ['rüşvet', 'doğruluğu'], 0.35),
    ('line', 'h1', 'H', 'Ali Rıza, bu ev böyle geçinmez. Borçlar birikti.', ['Borçlar'], 0.3),
    ('line', 'a1', 'A', 'Merak etme Hayriye. Eski öğrencim Muzaffer bana iş verdi.', ['Muzaffer', 'iş'], 0.3),
    ('line', 'y1', 'Y', 'Maaşı iyi mi babacığım?', ['Maaşı'], 0.25),
    ('line', 'a2', 'A', 'İyi kızım. Ama önce borçlar.', ['borçlar.'], 0.3),
    ('line', 'y2', 'Y', 'Hep önce borçlar.', ['Hep'], 0.3),
    ('line', 'h5', 'H', 'Kızların çeyizi de var, unutma.', ['çeyizi'], 0.3),
    ('line', 'a13', 'A', 'Unutmadım, Hayriye. Ben hiçbir şeyi unutmam.', ['hiçbir', 'şeyi'], 0.4),
    # 3 YAZIHANE, gündüz: Muzaffer, Leman işe girer
    ('scene', 3),
    ('beat', 'giris', 1.2),        # Ali Rıza Bey yazıhaneye girer, şapkasını asar
    ('line', 'm1', 'M', 'Hocam! Sizin gibi namuslu bir adam bu şirketin şerefidir!', ['namuslu', 'şerefidir.'], 0.3),
    ('line', 'a3', 'A', 'Estağfurullah. Ben işimi yaparım, o kadar.', ['işimi'], 0.3),
    ('line', 'm5', 'M', 'Size en güzel masayı ayırdım, hocam.', ['masayı'], 0.3),
    ('line', 'a14', 'A', 'Masa değil, iş önemli.', ['iş'], 0.3),
    ('beat', 'hesap', 1.2),        # Ali Rıza Bey defterin başında, kalemle hesap tutar
    ('beat', 'kapi', 1.0),         # buzlu camlı kapı açılır, Leman girer
    ('line', 'e1', 'E', 'Ali Rıza Amca... Babam öldü. Bana bir iş lazım.', ['öldü.', 'iş'], 0.3),
    ('line', 'a4', 'A', 'Muzaffer, bu çocuğa bir iş verelim.', ['iş', 'verelim.'], 0.3),
    ('line', 'm2', 'M', 'Sizin hatırınız için, hocam. Yarın başlasın.', ['hatırınız'], 0.3),
    ('beat', 'ay', 1.8),           # kart: BİR AY SONRA; daktilo sesi
    # 4 YAZIHANE, bir ay sonra: Leman değişmiş
    ('scene', 4),
    ('line', 'n3', 'N', 'Bir ayda Leman değişti. Yeni elbiseler, inci kolye, ipek eldiven.', ['inci', 'kolye,'], 0.3),
    ('line', 'a5', 'A', 'Leman, bu kolye senin maaşınla alınmaz.', ['maaşınla'], 0.3),
    ('line', 'e2', 'E', 'Hediye, amca. Siz merak etmeyin.', ['Hediye,'], 0.35),
    ('beat', 'aksam', 1.6),        # kart: O AKŞAM; lamba yanan yazıhane, Ali Rıza Bey gözlüğü için döner
    # 5 YAZIHANE, gece: gördü
    ('scene', 5),
    ('beat', 'gordu', 1.8),        # kapı aralığı: Muzaffer Leman'ın elini tutuyor; Ali Rıza Bey donar, gözlük kutusu düşer
    ('line', 'e3', 'E', 'Amca! Siz gitmemiş miydiniz?', ['gitmemiş'], 0.3),
    ('line', 'a6', 'A', 'Kızım, bu yol yol değil. Rahmetli babana ne derim?', ['yol', 'değil.'], 0.3),
    ('line', 'e4', 'E', 'Devir değişti, amca. Herkes böyle yaşıyor.', ['Devir', 'değişti,'], 0.3),
    ('line', 'a7', 'A', 'Herkes yaşasın. Sen yaşama!', ['Sen', 'yaşama!'], 0.6),
    # 6 YAZIHANE, ertesi sabah: kanca yerine oturur
    ('scene', 6),
    ('line', 'a8', 'A', 'Bu istifamdır, Muzaffer Bey!', ['istifamdır,'], 0.3),
    ('line', 'm3', 'M', 'Bir kız yüzünden mi, hocam?!', ['kız'], 0.3),
    ('line', 'a9', 'A', 'Kız yüzünden değil. Aynaya bakabilmek için.', ['Aynaya'], 0.3),
    ('line', 'm4', 'M', 'Bu devirde namusla karın doymaz, hocam.', ['namusla', 'doymaz,'], 0.3),
    ('line', 'a10', 'A', 'Doymasın!', ['Doymasın!'], 0.3),
    ('beat', 'cikis', 1.4),        # şapkasını alır, çıkar; kapı kapanır
    # 7 KONAK, akşam sofrası
    ('scene', 7),
    ('line', 'a11', 'A', 'Bugün istifa ettim.', ['istifa'], 0.1),
    ('beat', 'sessiz', 1.2),       # kaşıklar durur, herkes ona bakar
    ('line', 'h2', 'H', 'Ne? Bu evi dürüstlükle mi doyuracaksın?', ['dürüstlükle'], 0.3),
    ('line', 'y3', 'Y', 'Ya bayram elbiselerimiz?', ['elbiselerimiz?'], 0.3),
    ('line', 'a12', 'A', 'Elbise değil bu, kızım. Haysiyet.', ['Haysiyet.'], 0.3),
    ('line', 'h3', 'H', 'Haysiyetle kasabın borcu ödenmiyor, Ali Rıza!', ['kasabın', 'borcu'], 0.45),
    ('line', 's1', 'S', 'Anne, baba! Bir bankada iş buldum. Yarın başlıyorum!', ['bankada', 'iş'], 0.1),
    ('beat', 'bakis', 1.2),        # bütün başlar Şevket'e döner; Hayriye gülümser
    ('line', 'h4', 'H', 'Aferin oğluma! Bu evin direği artık sensin!', ['direği'], 0.3),
    ('line', 's2', 'S', 'Baba, sen hiç üzülme.', ['üzülme.'], 0.4),
    ('line', 'n4', 'N', 'O akşam sofrada herkes Şevket\'e baktı. Evin reisi değişmişti.', ['reisi', 'değişmişti.'], 0.6),
    ('beat', 'yaprak', 2.0),       # pencerede bahçeden bir yaprak düşer; Ali Rıza Bey masanın ucunda yalnız
    # 8 bitiş kartı
    ('scene', 8),
    ('beat', 'end', 6.0),
]
VOICES = {'A': 'Enceladus', 'H': 'Pulcherrima', 'S': 'Puck', 'Y': 'Laomedeia', 'M': 'Sadachbia', 'E': 'Autonoe', 'N': 'Sadaltager'}   # 8 Aralik: Cem D örneğini seçti (nefesli Ali Rıza)
NAMES = {'A': 'Ali Rıza', 'H': 'Hayriye', 'S': 'Şevket', 'Y': 'Leyla', 'M': 'Muzaffer', 'E': 'Leman', 'N': 'Anlatıcı'}
_DIZI = ("Bu bir radyo tiyatrosu kaydı. 1920'ler İstanbul'unda, eski bir konakta ve bir yazıhanede geçen bir aile dramı. "
         'Oyuncular metni okumuyor, sahneyi gerçekten yaşıyor: doğal nefesler, duraksamalar, sesin titremesi, öfkede yükselme, '
         'kırgınlıkta kısılma. Düz okuma, spiker tonu ve robotik vurgu yok. ')
_A = 'Ali Rıza: altmışlarında, yorgun, onuru kırılmış ama dik duran bir baba; çoğu zaman alçak ve bitkin, gerektiğinde kısa ve kararlı. '
_M = 'Muzaffer: kırklarında, şişman, rahat ve kendinden emin bir iş adamı; kibar ama alaycı, eski hocasına saygılı görünür. '
_E = 'Leman: yirmili yaşlarında genç bir kadın; önce ürkek ve muhtaç, sonra savunmacı ve meydan okuyan. '
_H = 'Hayriye: elli yaşlarında, borçtan bunalmış anne; sitemkâr, öfkede bağıran, acı ve hırçın; oğlunu övünce sesi yumuşar ve gururlanır. '
_Y = 'Leyla: on dokuz yaşında şımarık kız; mızmız, dudak büken, ağlamaklı. '
_S = 'Şevket: yirmi altı yaşında, iyi kalpli oğul; müjdeyi verirken nefes nefese ve sevinçli, babasını teselli ederken şefkatli. '
_SON = 'Her replikten sonra kısa bir an dur.'
GROUPS = {
    'am': dict(ids=['m1', 'a3', 'm5', 'a14', 'm2', 'a8', 'm3', 'a9', 'm4', 'a10'],
               style=_DIZI + _A + _M + 'Önce Muzaffer hocasını içtenlikle, biraz gösterişle karşılar. Sonra istifa sahnesi: Ali Rıza '
                     '"Bu istifamdır, Muzaffer Bey!" cümlesini titreyen bir öfkeyle ama kesin, "Doymasın!" kelimesini kısa ve soğuk söyler; '
                     'Muzaffer "Bir kız yüzünden mi, hocam?!" cümlesini şaşkın ve iğneleyici söyler. ' + _SON),
    'ae': dict(ids=['e1', 'a4', 'e2', 'a5', 'e3', 'a6', 'e4', 'a7'],
               style=_DIZI + _A + _E + 'Leman "Babam öldü." derken sesi titrer; "Amca! Siz gitmemiş miydiniz?" cümlesini yakalanmış gibi telaşla söyler. '
                     'Ali Rıza "Herkes yaşasın. Sen yaşama!" cümlesini kırgın, yavaş ve kararlı söyler. ' + _SON),
    'ah': dict(ids=['h1', 'a1', 'h5', 'a13', 'h2', 'a11', 'h3', 'a12', 'h4', 'a2'],
               style=_DIZI + _A + _H + 'Önce sabah: Hayriye sitemkâr, Ali Rıza yatıştırıcı. Sonra akşam: Ali Rıza "Bugün istifa ettim." cümlesini alçak ve bitkin; '
                     'Hayriye önce şaşkın, sonra "Haysiyetle kasabın borcu ödenmiyor, Ali Rıza!" cümlesini bağırarak, acıyla söyler; '
                     '"Aferin oğluma!" derken sesi sevinçle yumuşar. ' + _SON),
    'ys': dict(ids=['y1', 's1', 'y2', 's2', 'y3'],
               style=_DIZI + _Y + _S + 'Leyla "Ya bayram elbiselerimiz?" cümlesini ağlamaklı söyler. Şevket "Anne, baba! Bir bankada iş buldum." '
                     'cümlesini kapıdan nefes nefese, sevinçle; "Baba, sen hiç üzülme." cümlesini şefkatle, alçak sesle söyler. ' + _SON),
    'n': dict(ids=['n1', 'n2', 'n3', 'n4'],
              style="Bir radyo tiyatrosunun anlatıcısı: 1920'ler İstanbul'unda geçen bir aile dramını sıcak, ağırbaşlı, hafif hüzünlü ve "
                    'merak uyandıran bir sesle, nefesleri ve duraksamaları doğal bırakarak anlatır; düz okuma yok. '
                    'Her paragraftan sonra belirgin biçimde, yaklaşık bir saniye dur:'),
}
GAP_SCALE = 0.8
LINES = {it[1]: dict(id=it[1], spk=it[2], text=it[3], hl=it[4], gap=round(it[5] * GAP_SCALE, 2)) for it in SEQ if it[0] == 'line'}
SEG_ALIAS = {'k1': 'a8', 'k2': 'm3'}      # kancadaki replikler 6. sahnedeki kayıtla aynı
VOICE_FX = {}
TEMPO = {'*': 1.0}
ABONE = [('a1', 0.3)]
ABONE_END = 1.8


def mix_plan(T):
    L = {l['id']: l for l in T['lines']}; S = T['scenes']; B = T['beats']; tot = T['total']
    st = lambda i: L[i]['start']; en = lambda i: L[i]['end']
    rng = np.random.default_rng(5)
    fx = [
        ('snap', 0.05, 0.6, {}),                                         # KANCA: mektup masaya vurulur
        ('whoosh', 0.02, 0.35, dict(d=0.4)),
        ('chime', B['title'][0] + 0.15, 0.45, dict(freqs=[440, 523, 659], d=2.4)),
        ('steps', B['giris'][0] + 0.1, 0.35, dict(d=1.0, rate=1.6)),
        ('slide', B['kapi'][0] + 0.1, 0.3, dict(d=0.7)),
        ('steps', B['kapi'][0] + 0.5, 0.3, dict(d=0.6, rate=2.2)),
        ('chime', B['ay'][0] + 0.2, 0.4, dict(freqs=[392, 494, 587], d=1.8)),
        ('chime', B['aksam'][0] + 0.15, 0.35, dict(freqs=[330, 392, 494], d=1.8)),
        ('slide', B['gordu'][0] + 0.1, 0.3, dict(d=0.8)),                # kapı aralanır
        ('snap', B['gordu'][0] + 1.15, 0.55, {}),                        # gözlük kutusu düşer
        ('steps', B['cikis'][0] + 0.2, 0.4, dict(d=0.9, rate=1.6)),
        ('slide', B['cikis'][0] + 1.0, 0.35, dict(d=0.5)),               # kapı kapanır
        ('tick', B['sessiz'][0] + 0.2, 0.45, dict(f=1500)), ('tick', B['sessiz'][0] + 1.2, 0.45, dict(f=1500)),   # duvar saati
        ('whoosh', B['bakis'][0] + 0.1, 0.25, dict(d=0.4)),
        ('chime', S[8] + 0.2, 0.45, dict(freqs=[440, 523, 659, 880], d=2.6)),
    ]
    for k in range(int((B['ay'][1] - B['ay'][0]) / 0.16)):            # daktilo tıkırtısı (BİR AY SONRA)
        fx.append(('tick', B['ay'][0] + 0.3 + k * 0.13 + float(rng.uniform(0, .04)), 0.35, dict(f=float(rng.uniform(1700, 2600)))))
    for k in range(10):                                                 # 4. sahnede arka planda daktilo
        fx.append(('tick', S[4] + 0.2 + k * 0.17, 0.25, dict(f=float(rng.uniform(1800, 2500)))))
    for t0 in (st(ABONE[0][0]) + ABONE[0][1], S[8] + ABONE_END):       # abone bandı: tık ve kısa zil
        fx += [('tick', t0 + 2.1, 0.45, {}), ('chime', t0 + 2.2, 0.28, dict(freqs=[880, 1319], d=0.9))]
    music = [(0.0, B['title'][1], 'gerilim', 0.7),
             (S[2] + 0.1, S[3], 'sicak', 0.7),
             (S[3] + 0.1, B['ay'][1], 'sicak', 0.55),
             (S[4], B['gordu'][0], 'sinsi', 0.6),
             (B['gordu'][0], S[6], 'gerilim', 0.85),
             (S[6] + 0.2, B['cikis'][1], 'gerilim', 0.6),
             (st('h2'), st('s1'), 'gerilim', 0.5),
             (B['bakis'][0], tot, 'huzun', 0.9)]
    return dict(pads=[], fx=fx, music=music)
