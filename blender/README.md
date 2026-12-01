# blender/ : örgü karakterler için Blender (Cycles) hattı

Özgür Atilla'nın 4 araç karşılaştırmasındaki 4. seviye: gerçek ışık hesabı. `yumurta/` motoru (Three.js) bölümün tamamını üretmeye devam eder; Blender **kanca planı, kapak ve özel anlar** içindir, çünkü kare başına süre yüksektir.

## Dosyalar
- `orgu3d.py`: kütüphane. Prosedürel örgü ipliği (V ilmek + lif + tüy parlaması), keçe, güvenlik gözü, dekor malzemeleri; `Karakter(ad, LOOK, konum)` amigurumi karakter (kadro.js'deki LOOK alanlarını okur: yarn, hair, fat, cloth, nose, antenna, tie, bigEyes, lashes, scarf, mustache, glasses, headR, height); animasyon yardımcıları `nefes`, `kirp`, `zipla`, `kol`, `kafa_egi`.
- `sahne_demo.py`: örnek sahne (Kiracı Uzaylı oturma odası, Zip ve Tobi, 3 sn). Yeni plan yazarken bunu kopyala.
- `.github/workflows/blender-render.yml`: Actions'ta paralel render, MP4'ü teslim dalına yazar.

## Kurulum (bulut oturumu ya da Actions)
```bash
pip install --break-system-packages bpy==5.3.0     # Python 3.13, ~430 MB, Cycles dahil
python3 blender/sahne_demo.py --still 24 --res 540x960 --samples 24 --out out/kontrol.png   # tek kare kontrol
```
Model, doku ya da logo indirilmez; her şey kodla üretilir. Gerçek kişi, telifli karakter ve marka çizilmez.

## Ölçülen süreler (2 Aralık 2026, Claude bulut oturumu, 2 CPU)
| Çözünürlük | Örnek | Kare başına |
|---|---|---|
| 360x640 | 24 | ~16 sn |
| 432x768 | 20 | ~20 sn |
| 1080x1920 | 40 | ~3,6 dk (2 CPU); Actions'ta ~2,2 dk (ölçüldü) |

Hesap: 3 sn'lik kanca = 72 kare. Actions'ta 12 paralel işle 1080x1920'de her iş 6 kare, iş başına ~16 dk (kurulum dahil), toplam ~20-30 dk. 3 dakikalık bölümün tamamı (4.320 kare) Actions'ta bile saatler sürer; bu yüzden **tam bölüm Blender'da render edilmez.**

## Kullanım kuralları
1. Kanca planı (ilk 2-3 sn) ve kapak karesi için Blender, kalan planlar `yumurta/` motoruyla. İki motorun karakterleri aynı LOOK renklerini kullanır.
2. Önce `--still` ile 540x960 kontrol karesi al, Read ile bak (eleştirmen döngüsü, aşağıda), sonra Actions'ta tam render: `gh workflow run blender-render.yml -f sahne=blender/<sahne>.py -f kareler=1-72 -f parca=12 -f ad=<tarih>-<dizi>-bNN-kanca`. Bitince `git fetch origin render/blender` ile `teslim/<ad>.mp4`.
3. Kamera kuralı (KIT 19 Kasım): plan içinde yalnızca yavaş itme ve kayma.
4. Örnek sayısı 40 ve OIDN gürültü giderme yeterli; artırma. Hareket bulanıklığı açık.

## Eleştirmen döngüsü (dream-loop fikri)
Render'dan önce her plan için tek satır **hedef** yaz: izleyici ne görmeli, ne hissetmeli, odak nerede. Kontrol karesini aldıktan sonra kareyi Read ile aç ve 5 ölçüte 1-5 puan ver: okunurluk (telefonda), odak (göz nereye gidiyor), ışık ve derinlik, ifade (yüz duyguyu taşıyor mu), kompozisyon (kenara yapışan, kesilen bir şey var mı). 4'ün altındaki her ölçüt için tek değişiklik yap ve kareyi yeniden al. En fazla 3 tur; 3. turda hâlâ 4 altı varsa planı basitleştir.
