// Yaprak Dökümü: örgü oyuncu kadrosu (dizi boyunca aynı kalır). Konuşmacı kodları senaryo.py ile aynıdır.
// Karakterler yalnızca romandan; televizyon dizisinin oyuncularına benzetilmez (diziler/yaprak/DIZI.md bölüm 0).
export const LOOK = {
  // Ali Rıza Bey: aile reisi, eski mutasarrıf; gri bıyık, tel gözlük, koyu takım, bordo kravat
  alirza: { yarn: '#9ab0c8', cloth: '#3a3f5a', sleeve: '#3a3f5a', tie: '#8a2a3a', mustache: '#d8d4cc', glasses: true, hair: { style: 'kisa', color: '#c4c4c8' }, headR: 150, height: 1.78 },
  // Hayriye Hanım: tombul, topuzlu, şallı anne
  hayriye: { yarn: '#d89a6a', cloth: '#6a4a5a', sleeve: '#6a4a5a', belly: true, scarf: '#a8566e', hair: { style: 'topuz', color: '#6a5248' }, lashes: true, headR: 150, height: 1.6 },
  // Şevket: büyük oğul, bankacı; ince bıyık, kırmızı kravat
  sevket: { yarn: '#7ab8d8', cloth: '#2f4a6a', sleeve: '#2f4a6a', tie: '#c8323a', mustache: '#3a2a26', hair: { style: 'kisa', color: '#2a1e1a' }, headR: 148, height: 1.76 },
  // Fikret: büyük kız, ciddi; topuz, gözlük
  fikret: { yarn: '#b8a8d8', cloth: '#5a5a7a', sleeve: '#5a5a7a', glasses: true, hair: { style: 'topuz', color: '#2a1a1a' }, lashes: true, headR: 146, height: 1.62 },
  // Leyla: kısa (bob) saç, pembe, hevesli
  leyla: { yarn: '#f0a0b8', cloth: '#d85a8a', sleeve: '#d85a8a', hair: { style: 'bob', color: '#3a2418' }, lashes: true, headR: 146, height: 1.6 },
  // Necla: uzun saç, turkuaz
  necla: { yarn: '#f2c86a', cloth: '#3aa0a0', sleeve: '#3aa0a0', hair: { style: 'uzun', color: '#8a4a24' }, lashes: true, headR: 144, height: 1.56 },
  // Ayşe: en küçük kız (konuşmaz)
  ayse: { yarn: '#a8d870', cloth: '#f2a03a', hair: { style: 'bob', color: '#6a3a24' }, lashes: true, headR: 140, height: 1.15 },
  // Ferhunde: siyah bob saç, kırmızı, krem şal (ilerideki bölümler)
  ferhunde: { yarn: '#e86a6a', cloth: '#8a1a3a', sleeve: '#8a1a3a', scarf: '#f2e6c8', hair: { style: 'bob', color: '#141018' }, lashes: true, headR: 146, height: 1.66 },
  // Muzaffer Bey: Ali Rıza Bey'in eski öğrencisi, şirket sahibi; şişman, kara bıyık
  muzaffer: { yarn: '#c8a070', fat: true, cloth: '#4a3a2a', mustache: '#1e1410', hair: { style: 'kisa', color: '#1e1410' }, headR: 154, height: 1.72 },
  // Leman: ilk hâli (sade) ve bir ay sonraki hâli (gösterişli: krem şal, koyu yeşil kadife)
  leman: { yarn: '#ffb07a', cloth: '#7a8a9a', sleeve: '#7a8a9a', hair: { style: 'uzun', color: '#c8602a' }, lashes: true, headR: 144, height: 1.6 },
  leman2: { yarn: '#ffb07a', cloth: '#1f6a4a', sleeve: '#1f6a4a', scarf: '#fbf6ea', hair: { style: 'uzun', color: '#c8602a' }, lashes: true, headR: 144, height: 1.6 },
};
export const SPK = { A: 'alirza', H: 'hayriye', S: 'sevket', F: 'fikret', Y: 'leyla', C: 'necla', R: 'ferhunde', M: 'muzaffer', E: 'leman' };   // N anlatıcının kartı yok
export const NAMES = { A: 'Ali Rıza', H: 'Hayriye', S: 'Şevket', F: 'Fikret', Y: 'Leyla', C: 'Necla', R: 'Ferhunde', M: 'Muzaffer', E: 'Leman', N: 'Anlatıcı' };
export const COLORS = { A: '#b8cce4', H: '#f2b88a', S: '#9ad2f0', F: '#d4c8f0', Y: '#ffb8cc', C: '#ffd88a', R: '#ff9a9a', M: '#e8c49a', E: '#ffc89a', N: '#e8e2d4' };
// aynı kişinin ikinci görünüşü: ağız ve konuşma ilk görünüşün koduyla çalışır
export const ALT = { leman2: 'leman' };
