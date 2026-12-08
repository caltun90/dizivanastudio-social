# Ali Rıza Bey'in Evi (dizivanastudio uyarlaması)

> **İsim kuralı (Cem, 8 Aralık 2026):** Dizinin adı "Ali Rıza Bey'in Evi". Romanın adı başlıkta, kapakta, etikette, hashtag'de ve videoda GEÇMEZ ("yaprak dökümü" TÜRKPATENT'te 2026/067196 ile AY SANAT adına tescilli). Açıklamada yalnızca: "Reşat Nuri Güntekin'in 1930 tarihli romanından uyarlanmıştır". Görsel: bölüm başına ChatGPT ile cümle başına bir sinematik kare (`bNN/kareler/`, `bNN/KARELER.md`), önemli anlar Gemini Veo ile hareketli (`bNN/veo/`), kurgu `motor/kurgu.py` + `bNN/kurgu.py`.

Reşat Nuri Güntekin'in 1930 tarihli romanı **Yaprak Dökümü**'nden, çizgi stili karakterlerle (renk ve görünüş aynı) bölüm bölüm uyarlama. Cem 8 Aralık 2026'da istedi.

## 0. Telif ve "diziden hiçbir şey" kuralı (KESİN)

- Reşat Nuri Güntekin Aralık 1956'da öldü. FSEK m.26-27'ye göre koruma ölümü izleyen yılın 1 Ocak'ından itibaren 70 yıl sürer: 31 Aralık 2026'da biter, roman **1 Ocak 2027'de kamu malı** olur. **Hiçbir bölüm 1 Ocak 2027 00:00'dan (Europe/Istanbul) önce yayınlanmaz, planlanan saat bundan önce olamaz.** Aralık ayında yalnızca üretilir ve depoda bekler.
- Kaynak YALNIZCA romandır. Kanal D'nin 2006-2010 televizyon dizisinden (senaristler Ece Yörenç, Melek Gençoğlu) HİÇBİR ŞEY kullanılmaz:
  - **Dizide olup romanda olmayan isimler yasak:** Oğuz (romanda Abdülvahap), Tekin soyadı, Neyir, Sedef, Yaman, Ceyda, Cem, Tahsin, Cevriye, "Ferhunde Güven" soyadı. Ailenin soyadı hiç söylenmez.
  - **Dizide olup romanda olmayan olaylar yasak:** Ferhunde'nin Şevket'i aldatması (romanda aldatmaz), Oğuz'un entrikaları, Almanya'ya kaçış, günümüzde geçen her şey (araba, telefon, gece kulübü).
  - **Müzik:** dizinin jeneriği ya da herhangi bir parçası, ona benzeyen bir melodi bile yok. Müzik yalnızca `motor/ses.py` içindeki kodla üretilen kendi beste modlarımız.
  - **Görüntü:** oyuncu yüzü, oyuncuya benzeyen karakter, dizinin logosu, yazı tipi, afiş düzeni yok. Karakterler çizgi stili karakterlerdir (renk ve görünüş aynı), renkleri ve görünüşleri aşağıda.
  - **Replikler:** dizinin hiçbir repliği ya da bilinen sözü kullanılmaz. Diyaloglar bizim yazdığımız özgün cümlelerdir; romanın metni de kelimesi kelimesine alınmaz (olaylar ve karakterler uyarlanır).
- Romanın olay sırasına sadık kalınır. Emin olunmayan bir ayrıntı (kim, ne zaman, nerede) en az iki güvenilir roman özetinden doğrulanır; doğrulanamazsa o ayrıntı bölümde belirsiz bırakılır, uydurulmaz. 1 Ocak 2027'den sonra romanın serbest metni de kaynak olarak okunabilir.
- Her açıklamanın sonunda: "Reşat Nuri Güntekin'in 1930 tarihli romanından uyarlanmıştır. Televizyon dizisiyle ilgisi yoktur." Başlık kartında küçük satır: "Reşat Nuri Güntekin'in romanından".

## 1. Dünya

Cumhuriyet'in ilk yılları, İstanbul. Ali Rıza Bey'in ailesi Bağlarbaşı'nda eski, ahşap, bahçeli bir konakta oturur. Dönem eşyası: gaz lambası, gramofon, sedir, ahşap kafes, daktilo, tramvay sesi. Modernleşme ile eski ahlak çatışır: aile reisi doğrulukta direnir, aile parayı ve eğlenceyi seçer; çocuklar "yapraklar gibi" birer birer dökülür.

Mekânlar (çizgi stili, `arkaplan/yaprak-<ad>.png`; eski yumurta setleri `yumurta/diziler/yaprak/ortak.js`):
- **KONAK** (x 0): salon ve sofra. Sedirli cumba penceresi (bahçe), uzun yemek masası, duvar saati, gaz lambası, kilim, giriş kapısı.
- **YAZIHANE** (x 100): Muzaffer Bey'in şirketi. Büyük masa, kasa, daktilo masası (Leman), pencereden şehir, şapkalık, buzlu camlı kapı.
- **SOKAK** (x 200): Bağlarbaşı'nda ahşap evler, arnavut kaldırımı, sokak lambası.
Sonraki bölümlerde gerekirse: banka gişesi, suare (salon yeniden döşenmiş hâli), hapishane görüş odası, hastane koğuşu, Taksim'de apartman dairesi. Her yeni mekân ortak.js'e eklenir.

## 2. Karakterler (romandan)

Konuşmacı kodu, görünüş (çizgi stili, `karakter/yaprak-<ad>/`; eski yumurta kadrosu yumurta/diziler/yaprak/kadro.js), ses (Gemini, b01'den beri gemini-3.8-flash-tts; anlatıcı N: Sadaltager):
- **A · Ali Rıza Bey:** aile reisi, eski mutasarrıf, katı ahlaklı, dürüst, içine kapanık, yorgun. Gri dalgalı saç, gri bıyık, yuvarlak gözlük, lacivert üç parça takım, bordo kravat, altın saat kösteği (pozlar: dur, uzgun, sert). Ses: Alnilam (gemini-3.8, canlı ve kararlı).
- **H · Hayriye Hanım:** eşi. Kızlarını evlendirmek için her değişikliğe razı, kocasını parasızlıkla suçlar. Kır topuz, mürdüm elbise, bordo örgü şal, altın küpe, tombul. Ses: Kore.
- **S · Şevket:** büyük oğul, bankacı, babasının en çok sevdiği; iyi niyetli ama zayıf. Koyu dalgalı saç, ince bıyık, lacivert takım, kırmızı kravat. Ses: Puck.
- **F · Fikret:** büyük kız, ciddi, babası gibi düşünür; evin gidişine dayanamayıp Adapazarı'nda yaşlı, dul bir adamla evlenir (ilk yaprak). Siyah topuz, yuvarlak gözlük, lila uzun elbise, dantel yaka. Ses: (b01'de konuşmuyor).
- **Y · Leyla:** gözü dışarıda, eğlenceye ve paraya düşkün; sonunda zengin bir avukatın metresi olur. Kahve bob saç, tüylü saç bandı, pembe 1920'ler elbisesi, uzun boncuk kolye. Ses: Laomedeia.
- **C · Necla:** Leyla'nın kardeşi; sıkıntıdan zengin bir Suriyeli (Abdülvahap) ile evlenir, adamın başka karıları çıkar. Uzun dalgalı kestane saç, krem kurdele, turkuaz elbise, beyaz yaka. Ses: (b01'de konuşmuyor).
- **Ayşe:** en küçük kız; konuşmaz, arka planda.
- **R · Ferhunde:** Şevket'in bankadaki daktilocu arkadaşı, evli bir kadın; boşanıp Şevket'le evlenir, evi davetlere ve savurganlığa sürükler; Şevket hapse girince evi terk eder. Romanda Şevket'i ALDATMAZ. Siyah bob saç, kırmızı, krem şal. Ses: Callirrhoe.
- **M · Muzaffer Bey:** Ali Rıza Bey'in eski öğrencisi, şirket sahibi; ona iş verir, Leman'la ilişkisi ortaya çıkınca Ali Rıza Bey istifa eder. Şişman, kara taranmış saç, kalın kara bıyık, yuvarlak gözlük, kahverengi üç parça takım, altın köstek, yüzük. Ses: Sadachbia.
- **E · Leman:** Ali Rıza Bey'in eski bir tanıdığının kızı, Leyla ile Necla'nın arkadaşı; Ali Rıza Bey'in aracılığıyla işe girer, patronuyla ilişkiye girer. Uzun bakır kızıl saç, yamalı gri hırka ve gri elbise (dur); süslü hali zümrüt yeşili elbise ve inci kolye (suslu). Ses: Autonoe.
- **V · Abdülvahap:** zengin Suriyeli; önce Leyla'ya talip olur, Necla'yı görünce fikir değiştirir; başka karıları vardır. (Dizideki "Oğuz" değildir; isim ve kişilik romandan.) Ses: Algenib.
- **N · Anlatıcı:** Achird. Kısa, şimdiki ya da geçmiş zaman, duyguyu söylemez.

## 3. Bölüm planı (23 bölüm, 1 Ocak 2027'den itibaren her gün 19:00)

Her bölüm kendi küçük hikâyesini bitirir, sonunda tek bir soru bırakır. Yapılar art arda tekrar etmez (KIT kural 1). "Dökülen yaprak" anları romandaki sıra: Fikret, Şevket, Ferhunde, Necla, Leyla.

| # | Yayın | Ad | Olay (romandan) | Yapı |
|---|---|---|---|---|
| 1 | 1 Oca | İstifa | Ali Rıza Bey eski öğrencisi Muzaffer'in şirketine girer, Leman'ı işe sokar, Leman'ın patronla ilişkisini görür, istifa eder. Akşam sofrada Şevket bankada iş bulduğunu söyler; bütün gözler ona döner. | Sondan bir an + geri dönüş |
| 2 | 2 Oca | Evin Yeni Reisi | Evin yükü Şevket'in maaşına kalır; Hayriye ile kızlar babaya saygısızlaşır; Ali Rıza Bey iş arar, bulamaz. | Tek gün, sabahtan akşama |
| 3 | 3 Oca | Daktilocu | Şevket bankada Ferhunde'yle yakınlaşır; Ferhunde evlidir. | Şevket'in gözünden |
| 4 | 4 Oca | Duyuldu | İlişki duyulur, Ferhunde'nin kocası öğrenir, Ferhunde bankadan çıkarılır, boşanır. | Dedikodu zinciri (kulaktan kulağa) |
| 5 | 5 Oca | Rıza | Şevket evlenmek ister; Ali Rıza Bey karşı çıkar; Hayriye'nin baskısı ve oğlunun aşkı karşısında razı olur. | Tek mekân, tek gece, gerçek zamanlı |
| 6 | 6 Oca | Gelin | Ferhunde eve gelir; eski eşyayı beğenmez. | Ferhunde'nin gözünden |
| 7 | 7 Oca | Yeni Salon | Salon yeniden döşenir, gramofon gelir, borçla alınır. | Önce/sonra |
| 8 | 8 Oca | Suare | İlk davet; Leyla ile Necla eğlenceye kapılır; Ali Rıza Bey odasına çekilir. | Neredeyse diyalogsuz (müzik ve bakışlar) |
| 9 | 9 Oca | İlk Yaprak | Fikret evin gidişine dayanamaz, Adapazarı'nda yaşlı, dul bir adamla evlenip gider. | Mektup biçimi (Fikret'in sesi) |
| 10 | 10 Oca | Kabarık Hesap | Masraflar büyür, Şevket'in maaşı yetmez. | Hesap defteri sayımıyla |
| 11 | 11 Oca | Kasa | Şevket bankadan gizlice para alır. | Gerilim, tek gece |
| 12 | 12 Oca | Teftiş | Açık ortaya çıkar. | Geri sayım |
| 13 | 13 Oca | İkinci Yaprak | Şevket ödeyemez, hapse girer. | Görüş odası, iki kişi |
| 14 | 14 Oca | Ferhunde Gider | Şevket hapisteyken Ferhunde evi terk eder (üçüncü yaprak). Şevket bunu bir kurtuluş gibi karşılar. | Tersten anlatım |
| 15 | 15 Oca | Eski Düzen | Ali Rıza Bey evin dizginlerini yeniden ele alır, davetler biter; kızlar sıkılır. | Düz anlatım |
| 16 | 16 Oca | Talip | Zengin Suriyeli Abdülvahap önce Leyla'ya talip olur, Necla'yı görünce fikir değiştirir. | Komedi tonlu görücü sahnesi |
| 17 | 17 Oca | Necla'nın Gidişi | Necla babasına rağmen evlenip Suriye'ye gider. | İstasyon vedası |
| 18 | 18 Oca | Dördüncü Yaprak | Necla'dan mektup: kocasının başka karıları var, "beni kurtar". | Mektup, Necla'nın sesi |
| 19 | 19 Oca | Avukat | Leyla'nın zengin bir avukatla görüldüğü duyulur. | Gizem, ipuçlarıyla |
| 20 | 20 Oca | Beşinci Yaprak | Ali Rıza Bey Leyla'yı evden kovar. | Tek mekân, kapı eşiği |
| 21 | 21 Oca | Felç | Ali Rıza Bey hafif felç geçirir; Hayriye onu suçlar. | Ali Rıza'nın gözünden |
| 22 | 22 Oca | Adapazarı | Fikret'in yanına gider, Fikret onu alamaz; İstanbul'a dönüp hastaneye düşer. | Yolculuk |
| 23 | 23 Oca | Son Yaprak | Leyla babasını hastaneden alıp Taksim'deki lüks dairesine götürür; Ali Rıza Bey orada rahattır ama huzuru yoktur. | Kapanış: başa dönüş (ilk bölümün sofrası) |

Bölüm sayısı ve sırası romana göre gerekirse değişebilir; değişirse bu tablo güncellenir.

Dizi bitince (24 Ocak) bütün bölümlerin yatay hâlleri tek filmde birleşir (KIT bölüm 9). Sonra sıradaki dizi: yine Reşat Nuri Güntekin (aynı tarihte kamu malı olan bir romanı, ör. Çalıkuşu, Acımak, Dudaktan Kalbe); Cem seçer.

## 4. Bölüm biçimi

- Süre 2:30-2:55 (Shorts, Reels ve TikTok için 3:00 altı). Dikey 9:16 + yatay 16:9.
- İlk 2 saniye kancası (KIT kural 16): bölümün en sert anından bir replik, kanca yazısı en fazla 5 kelime.
- Başlık kartı: "ALİ RIZA BEY'İN EVİ" + "N. Bölüm: Ad". Kaynak satırı yalnızca son kartta ve açıklamada: "Reşat Nuri Güntekin'in 1930 tarihli romanından uyarlanmıştır".
- Sonda soru kartı ve "Bir sonraki bölümde: <ad>". "Yarın" denmez.
- Ton: dram. Gülen yüz yalnızca gerçekten neşeli anlarda (davet, para sevinci); Ali Rıza Bey neredeyse hiç gülmez.
- Müzik modları: `huzun` (yavaş piyano, la minör; ailenin dağılışı), `sicak` (konak sabahları), `gerilim` (yazıhane, banka, kasa), `gizem` (soru kartı), `sinsi` (dedikodu, entrika). `komik` bu dizide kullanılmaz.
- Paylaşım saati: her gün 19:00 (Instagram Reels ve TikTok Buffer ile; YouTube Short ve yatay YouTube API ile). Başlık: "<olay cümlesi> | Ali Rıza Bey'in Evi N. Bölüm".

## 5. Süreklilik notları (her bölüm sonunda güncelle)

- b01: Ali Rıza Bey Muzaffer'in yazıhanesinden istifa etti. Leman yazıhanede kaldı. Şevket yarın bir bankada işe başlıyor. Ailede para sıkıntısı var, borçlar birikti. Fikret sessiz, babasının yanında; Leyla ile Necla yeni elbise istiyor.
