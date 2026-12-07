// Yaprak Dökümü, 1. bölüm: İstifa. Yapı: sondan bir an (yazıhanede istifa) + geri dönüş (birkaç hafta önce) + akşam sofrası.
// Kaynak yalnızca roman; televizyon dizisinden hiçbir şey yok (diziler/yaprak/DIZI.md bölüm 0).
// Görsel fikirler: masaya vurulan istifa mektubu, Leman'ın bir ayda değişen kıyafeti, gece yazıhanede aralanan kapı ve düşen gözlük kutusu,
// sofrada bütün başların Şevket'e dönmesi, pencerenin önünden düşen yaprak.
import { CamPath } from '/engine/src/camera.js';
import * as O from '/diziler/yaprak/ortak.js';
export { TOON, LOOK } from '/diziler/yaprak/ortak.js';

export const NAME = 'yaprak-b01';
export const FPS = 30;
export let DUR = 10;
export const CUES = [];
export const CAPTION = { colors: O.COLORS, names: O.NAMES, font: O.FONT };
let K, Z, cp;
const { KONAK: KN, YAZIHANE: YZ, clamp01, lerp, ramp } = O;

// ---- yerler
const ALI_ISTIFA = [.35, 0, -.95];                 // yazıhane: Muzaffer'in masasının önü (istifa)
const LEMAN_GIRIS = [-2.55, 0, -.35];               // Leman kapıdan girip Ali Rıza'nın masasının önüne gelir
const ALI_LEMAN = [2.25, 0, -.3];                   // 4. sahne: Ali Rıza, Leman'ın masasının yanında
const MUZ_EL = [.75, 0, -1.55], LEM_EL = [1.45, 0, -1.4];   // gece: Muzaffer Leman'ın elini tutuyor (büyük masanın önü)
const ALI_KAPI = [-3.55, 0, .45];                   // gece: kapının eşiği
const dec = (t, t0, k = 4) => t < t0 ? 0 : Math.exp(-(t - t0) * k);

export async function setup(ctx) {
  K = await O.kur(ctx, { kim: ['alirza', 'hayriye', 'sevket', 'fikret', 'leyla', 'necla', 'muzaffer', 'leman', 'leman2'] });
  Z = O.zaman(ctx); DUR = O.sure(ctx);
  const { S, B, SC } = Z;
  const YK = (p, o) => O.yakin('konak', p, ctx, o), YY = (p, o) => O.yakin('yazihane', p, ctx, o);
  const L = ctx.LAND ? .8 : 1;
  const SOFRA_GENIS = { pos: [.65, 1.75, 2.9], look: [.65, 1.1, -1.9], fov: 52 * L };
  const SOFRA_ON = { pos: [.75, 1.45, 1.1], look: [.75, 1.2, -2.25], fov: 46 * L };
  const ISTIFA = O.ikili('yazihane', ALI_ISTIFA, YZ.muz, ctx, { uzak: 3.2, h: 1.4 });
  const ELELE = { pos: [100 + 1.2, 1.4, 1.3], look: [100 + 1.1, 1.15, -1.5], fov: 44 * L };
  const KAPIDAN = { pos: [100 - 1.2, 1.5, 2.4], look: [100 - 3.6, 1.2, .4], fov: 48 * L };
  const SON = { pos: [.65, 1.6, 3.4], look: [.65, ctx.LAND ? 1.45 : 1.2, -1.9], fov: 50 * L };
  cp = new CamPath([
    // 1 KANCA: istifa mektubu masaya
    { t: 0, ...ISTIFA, creep: 1.0 },
    { t: .05, move: 'cut', ...YY(ALI_ISTIFA, { h: 1.62, uzak: 2.6, yan: -.3 }), creep: .9 },
    { t: S('k2') - .05, move: 'whip', dur: .25, ...YY(YZ.muz, { h: 1.4, uzak: 2.9, yan: .3 }), creep: .5 },
    { t: B('title')[0] + .1, move: 'cut', ...O.plan('yazihane.genis', ctx), creep: .3 },
    // 2 konak sabahı
    { t: SC(2), move: 'cut', ...O.plan('konak.pencere', ctx), creep: .4 },
    { t: S('n2') - .1, move: 'cut', ...SOFRA_GENIS, creep: .35 },
    { t: S('h1') - .05, move: 'cut', ...YK(KN.uc, { h: 1.3, uzak: 2.7, yan: -.3 }), creep: .3 },
    { t: S('a1') - .05, move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.8, yan: .3 }), creep: .3 },
    { t: S('y1') - .05, move: 'cut', ...YK(KN.sofra2, { h: 1.3, uzak: 2.6, yan: .2 }), creep: .3 },
    { t: S('a2') - .05, move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.5, yan: .2 }), creep: .3 },
    { t: S('y2') - .05, move: 'cut', ...O.ikili('konak', KN.sofra2, KN.sofra3, ctx, { uzak: 3.0, h: 1.3 }), creep: .3 },
    { t: S('h5') - .05, move: 'cut', ...YK(KN.uc, { h: 1.3, uzak: 2.5, yan: -.25 }), creep: .3 },
    { t: S('a13') - .05, move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.3, yan: .25 }), creep: .5 },
    // 3 yazıhane, gündüz
    { t: SC(3), move: 'cut', ...O.plan('yazihane.genis', ctx), creep: .3 },
    { t: S('m1') - .05, move: 'cut', ...YY(YZ.muzOn, { h: 1.55, uzak: 2.9, yan: .3 }), creep: .3 },
    { t: S('a3') - .05, move: 'cut', ...YY(YZ.aliOn, { h: 1.5, uzak: 2.8, yan: -.3 }), creep: .3 },
    { t: S('m5') - .05, move: 'cut', ...O.ikili('yazihane', YZ.aliOn, YZ.muzOn, ctx, { uzak: 5.2, h: 1.5, fov: 52 }), creep: .3 },
    { t: S('a14') - .05, move: 'cut', ...YY(YZ.aliOn, { h: 1.5, uzak: 2.4, yan: .25 }), creep: .3 },
    { t: B('hesap')[0], move: 'cut', ...O.plan('yazihane.ali', ctx), creep: .4 },
    { t: B('kapi')[0], move: 'cut', ...O.plan('yazihane.kapi', ctx), creep: .3 },
    { t: S('e1') - .05, move: 'cut', ...YY(LEMAN_GIRIS, { h: 1.3, uzak: 2.6, yan: .3 }), creep: .35 },
    { t: S('a4') - .05, move: 'cut', ...YY(YZ.ali, { h: 1.5, uzak: 2.9, yan: .3 }), creep: .3 },
    { t: S('m2') - .05, move: 'cut', ...YY(YZ.muz, { h: 1.45, uzak: 2.8, yan: -.3 }), creep: .3 },
    { t: B('ay')[0], move: 'cut', ...O.plan('yazihane.daktilo', ctx), creep: .3 },
    // 4 bir ay sonra
    { t: SC(4), move: 'cut', ...YY(YZ.leman, { h: 1.3, uzak: 2.6, yan: .3 }), creep: .5 },
    { t: S('a5') - .05, move: 'cut', ...O.ikili('yazihane', ALI_LEMAN, YZ.leman, ctx, { uzak: 3.0, h: 1.4 }), creep: .3 },
    { t: S('e2') - .05, move: 'cut', ...YY(YZ.leman, { h: 1.25, uzak: 2.3, yan: -.2 }), creep: .4 },
    { t: B('aksam')[0], move: 'cut', ...O.plan('yazihane.genis', ctx), creep: .3 },
    // 5 gece: gördü
    { t: SC(5), move: 'cut', ...ELELE, creep: .4 },
    { t: B('gordu')[0] + 1.25, move: 'cut', ...KAPIDAN, creep: .5 },
    { t: S('e3') - .05, move: 'whip', dur: .25, ...YY(LEM_EL, { h: 1.3, uzak: 2.5, yan: .3 }), creep: .3 },
    { t: S('a6') - .05, move: 'cut', ...YY(ALI_KAPI, { h: 1.5, uzak: 2.8, yan: .7 }), creep: .3 },
    { t: S('e4') - .05, move: 'cut', ...YY(LEM_EL, { h: 1.3, uzak: 2.3, yan: -.2 }), creep: .3 },
    { t: S('a7') - .05, move: 'cut', ...YY(ALI_KAPI, { h: 1.5, uzak: 2.3, yan: .5 }), creep: .5 },
    // 6 ertesi sabah: istifa
    { t: SC(6), move: 'cut', ...ISTIFA, creep: .4 },
    { t: S('m3') - .05, move: 'cut', ...YY(YZ.muz, { h: 1.4, uzak: 2.8, yan: .3 }), creep: .3 },
    { t: S('a9') - .05, move: 'cut', ...YY(ALI_ISTIFA, { h: 1.5, uzak: 2.6, yan: -.3 }), creep: .3 },
    { t: S('m4') - .05, move: 'cut', ...YY(YZ.muz, { h: 1.4, uzak: 2.5, yan: -.2 }), creep: .3 },
    { t: S('a10') - .05, move: 'cut', ...YY(ALI_ISTIFA, { h: 1.5, uzak: 2.2, yan: .2 }), creep: .5 },
    { t: B('cikis')[0] + .1, move: 'cut', ...O.plan('yazihane.kapi', ctx), creep: .25 },
    // 7 akşam sofrası
    { t: SC(7), move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.8, yan: .3 }), creep: .3 },
    { t: B('sessiz')[0], move: 'cut', ...SOFRA_GENIS, creep: .5 },
    { t: S('h2') - .05, move: 'cut', ...YK(KN.uc, { h: 1.3, uzak: 2.6, yan: -.3 }), creep: .3 },
    { t: S('y3') - .05, move: 'cut', ...YK(KN.sofra2, { h: 1.3, uzak: 2.5, yan: .2 }), creep: .3 },
    { t: S('a12') - .05, move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.6, yan: .3 }), creep: .3 },
    { t: S('h3') - .05, move: 'cut', ...YK(KN.uc, { h: 1.3, uzak: 2.3, yan: -.2 }), creep: .4 },
    { t: S('s1') - .05, move: 'cut', ...YK(KN.sofra4, { h: 1.4, uzak: 2.8, yan: -.3 }), creep: .3 },
    { t: B('bakis')[0], move: 'cut', ...SOFRA_ON, creep: .4 },
    { t: S('h4') - .05, move: 'cut', ...O.ikili('konak', KN.sofra4, KN.uc, ctx, { uzak: 3.2, h: 1.35 }), creep: .3 },
    { t: S('s2') - .05, move: 'cut', ...YK(KN.sofra4, { h: 1.4, uzak: 2.5, yan: .2 }), creep: .3 },
    { t: S('n4') - .05, move: 'cut', ...SOFRA_GENIS, creep: .4 },
    { t: B('yaprak')[0], move: 'cut', ...O.plan('konak.pencere', ctx), creep: .3 },
    { t: B('yaprak')[0] + 1.5, move: 'cut', ...YK(KN.bas, { h: 1.5, uzak: 2.3, yan: .25 }), creep: .6 },
    // 8 bitiş
    { t: SC(8), move: 'cut', ...SON, creep: .2 },
  ], { fps: FPS });
  cp.k.forEach((k, i) => { const d = (i + 1 < cp.k.length ? cp.k[i + 1].t : DUR) - k.t; if (i > 0) k.creep = Math.min(k.creep ?? .25, .43 / Math.max(.5, d)); });
  cp.kick(.06, 1.0).kick(B('gordu')[0] + 1.5, .5).kick(S('a8') + .05, .7).kick(B('cikis')[0] + 1.1, .4);
}

export function frame(t, ctx) {
  const { cam } = ctx, { S, E, B, SC, on } = Z;
  const c = cp.apply(cam, t);
  const yer = O.mekanOf(cam);
  O.mekan(K, yer);
  const fr = (id, f) => S(id) + (E(id) - S(id)) * f;
  // ışık: konak sabah (2) ve akşam (7, 8); yazıhane gündüz (1, 3, 4, 6) ve gece (5; "O AKŞAM" kartından itibaren)
  O.konakGun(K, t < SC(7) ? 1 : 0);
  const geceYZ = t >= B('aksam')[0] + .9 && t < SC(6);
  O.yazihaneGun(K, geceYZ ? 0 : 1, { aliLamba: 0 });
  O.saat(K, t, t < SC(7) ? 8.1 : 7.4);
  O.yaprak(K, B('yaprak')[0] + .1, t);
  // kapılar: Leman girer (3), Ali Rıza gece kapıyı aralar (5), çıkar (6)
  O.yzKapi(K, t >= B('kapi')[0] && t < S('e1') ? O.backOut(clamp01((t - B('kapi')[0]) / .45)) * (1 - ramp(t, B('kapi')[1] - .1, S('e1')))
    : t >= SC(5) && t < SC(6) ? (t < B('gordu')[0] + 1.25 ? 0 : .55 * clamp01((t - B('gordu')[0] - 1.25) / .3))
    : t >= B('cikis')[0] + 1.25 ? .9 * clamp01((t - B('cikis')[0] - 1.25) / .3) * (1 - ramp(t, B('cikis')[1] - .4, B('cikis')[1])) : 0);
  O.kapi(K, 0);

  if (yer === 'yazihane') yazihane(t, cam, fr);
  else konak(t, cam, fr);
  return O.bak(K, cam, c);
}

function yazihane(t, cam, fr) {
  const { S, E, B, SC, on } = Z;
  // ================= ALİ RIZA =================
  {
    let pos = YZ.ali, ap = { ...O.canli(Z, 'alirza', t), expr: 'neutral', look: .5 };
    if (t < SC(2)) {                                                              // KANCA: mektubu masaya vurur
      pos = ALI_ISTIFA; const u = t;
      Object.assign(ap, { expr: 'focused', lid: .25, look: .8, lookY: .1, propR: 'mektup', armR: u < .25 ? [120, 20] : [70, 35], lean: u < .3 ? 6 * (1 - u / .3) : 0, squash: .06 * dec(t, .05, 6) });
      if (t > E('k1')) Object.assign(ap, { propR: null, armR: [16, 8] });
    } else if (t < SC(4)) {                                                       // 3: gündüz
      const w = O.yuru(t, B('giris')[0], B('giris')[1] - .1, YZ.kapiIci, YZ.aliOn); pos = w.pos;
      Object.assign(ap, { walk: w.walk, lean: w.moving ? 2 : 0, look: w.moving ? .6 : .7, expr: 'neutral' });
      if (t < B('giris')[0] + .5) ap.propL = 'sapka', ap.armL = [40, 60];
      if (on('m1', t)) Object.assign(ap, { expr: 'neutral', lid: .35, look: .8 });
      if (on('a3', t) || on('a14', t)) Object.assign(ap, { look: .6, lid: .3 });
      if (t >= B('hesap')[0]) { pos = YZ.ali; Object.assign(ap, { walk: null, lean: 0, look: 0, lookY: .7, lid: .45, expr: 'focused', propR: 'pen', armR: [55 + Math.sin(t * 6) * 6, 60], armL: [40, 70] }); }
      if (t >= B('kapi')[0] + .4) Object.assign(ap, { lookY: .1, look: -.8, expr: 'neutral', armR: [30, 40], propR: null });
      if (t >= S('e1') && t < S('a4')) Object.assign(ap, { expr: on('e1', t) && t > fr('e1', .3) ? 'worried' : 'neutral', look: -.7 });
      if (t >= S('a4')) Object.assign(ap, { look: .8, expr: 'neutral', armR: on('a4', t) ? [60, 40] : [16, 8] });
    } else if (t < B('aksam')[0]) {                                               // 4: Leman'ın masasının yanında
      const w = O.yuru(t, SC(4) + .3, S('a5') - .2, YZ.aliOn, ALI_LEMAN); pos = w.pos;
      Object.assign(ap, { walk: w.walk, lean: w.moving ? 2 : 0, look: .7, lookY: .25, expr: 'focused', lid: .3 });
      if (on('a5', t)) Object.assign(ap, { expr: 'worried', armR: [55, 40], look: .8 });
      if (t >= S('e2')) Object.assign(ap, { expr: 'worried', look: .8, lid: .2 });
    } else if (t < SC(6)) {                                                       // 5: gece, kapı eşiği
      pos = ALI_KAPI;
      if (t < B('gordu')[0] + 1.25) { Object.assign(ap, { look: .9, expr: 'neutral' }); }
      else {
        const u = t - B('gordu')[0] - 1.25;
        Object.assign(ap, { expr: 'surprised', blink: 0, look: .9, lookY: .05, propL: u < .3 ? 'gozluk' : null, armL: u < .3 ? [50, 40] : [16, 8], squash: -.08 * dec(t, B('gordu')[0] + 1.2, 5) });
        if (t >= S('e3')) Object.assign(ap, { expr: 'worried' });
        if (on('a6', t)) Object.assign(ap, { expr: 'worried', armR: [50, 40], lid: .1 });
        if (t >= S('e4') && t < S('a7')) Object.assign(ap, { expr: 'neutral', lid: .4 });
        if (t >= S('a7')) Object.assign(ap, { expr: 'angry', lid: .35, look: .9, lookY: 0 });
      }
    } else {                                                                      // 6: istifa ve çıkış
      pos = ALI_ISTIFA;
      Object.assign(ap, { expr: 'focused', lid: .3, look: .8 });
      if (t < S('m3')) { const u = t - S('a8'); Object.assign(ap, { propR: u < 1.6 ? 'mektup' : null, armR: u < 1.6 ? (u < .2 ? [120, 20] : [70, 35]) : [16, 8], squash: .06 * dec(t, S('a8') + .1, 6) }); }
      if (on('a9', t)) Object.assign(ap, { expr: 'neutral', lid: .4, armR: [40, 50] });
      if (on('m4', t)) Object.assign(ap, { expr: 'neutral', lid: .45 });
      if (t >= S('a10')) Object.assign(ap, { expr: 'angry', lid: .4, armR: [16, 8] });
      if (t >= B('cikis')[0]) { const w = O.yuru(t, B('cikis')[0] + .2, B('cikis')[1] - .2, ALI_ISTIFA, [YZ.kapi[0] + .2, 0, YZ.kapi[2]]); pos = w.pos;
        Object.assign(ap, { walk: w.walk, flip: w.flip, lean: w.moving ? 2 : 0, expr: 'neutral', lid: .45, look: -.8, propL: 'sapka', armL: [40, 60] }); }
    }
    if (!(t >= B('cikis')[1] - .25 && t < SC(7))) O.oyna(K, 'alirza', pos, cam, ap);
  }
  // ================= MUZAFFER =================
  {
    let pos = YZ.muz, mp = { ...O.canli(Z, 'muzaffer', t), expr: 'smug', look: -.6 };
    if (t < SC(2)) Object.assign(mp, { expr: t < S('k2') ? 'surprised' : 'smug', look: -.7, lookY: t < S('k2') ? .35 : 0, blink: t < S('k2') ? 0 : mp.blink, lid: .2, squash: -.06 * dec(t, .1, 5) });
    else if (t < SC(4)) {
      const w = O.yuru(t, B('giris')[0] + .3, B('giris')[1], YZ.muz, YZ.muzOn); pos = w.pos;
      Object.assign(mp, { walk: w.walk, flip: false, expr: 'happy', look: -.8, armR: [120, 30], armL: [120, 30] });
      if (t >= S('m1')) Object.assign(mp, { expr: on('m1', t) ? 'happy' : 'smile', armR: on('m1', t) ? [70, 40] : [16, 8], armL: [16, 8] });
      if (on('m5', t)) Object.assign(mp, { expr: 'proud', armR: [80, 25] });
      if (t >= B('hesap')[0]) { pos = YZ.muz; Object.assign(mp, { walk: null, expr: 'neutral', look: .1, lookY: .5, lid: .3 }); }
      if (t >= B('kapi')[0] + .4) Object.assign(mp, { look: -.9, lookY: 0, expr: 'smug', lid: .35 });
      if (on('a4', t)) Object.assign(mp, { look: -.8, expr: 'neutral' });
      if (t >= S('m2')) Object.assign(mp, { expr: 'smile', look: -.8, armR: on('m2', t) ? [60, 40] : [16, 8] });
    } else if (t < B('aksam')[0]) { Object.assign(mp, { look: .6, lookY: .2, expr: 'smug', lid: .3 }); }   // arkada, Leman'a bakar
    else if (t < SC(6)) {                                                         // gece: elini tutar, yakalanır
      pos = MUZ_EL;
      Object.assign(mp, { look: .7, expr: 'smile', lid: .3, armR: [75, 25] });
      if (t > B('gordu')[0] + 1.5) Object.assign(mp, { expr: 'surprised', look: -.9, blink: 0, sweat: 1, armR: [16, 8] });
      if (t >= S('e3') + .5) Object.assign(mp, { expr: 'worried', look: .3, lookY: .4, sweat: 1, blink: mp.blink });
    } else {
      Object.assign(mp, { expr: 'surprised', look: -.7, lookY: .3, lid: 0 });
      if (t >= S('m3')) Object.assign(mp, { expr: 'worried', lookY: .1 });
      if (on('m4', t)) Object.assign(mp, { expr: 'smug', lid: .4, armR: [70, 35], look: -.6 });
      if (t >= S('a10')) Object.assign(mp, { expr: 'surprised', blink: 0 });
      if (t >= B('cikis')[0]) Object.assign(mp, { expr: 'smug', lid: .5, look: -.9, armR: [16, 8], blink: mp.blink });
    }
    if (t >= SC(5) && t < B('aksam')[0]) {}
    O.oyna(K, 'muzaffer', pos, cam, mp);
  }
  // ================= LEMAN =================
  const lemanVar = (t >= B('kapi')[0] + .2 && t < SC(6)) || t >= SC(6);
  if (lemanVar) {
    const k = t < B('ay')[0] ? 'leman' : 'leman2';
    let pos = YZ.leman, lp = { ...O.canli(Z, k, t), expr: 'neutral', look: -.6 };
    if (t < B('ay')[0]) {                                                          // ilk gün: ürkek
      const w = O.yuru(t, B('kapi')[0] + .35, B('kapi')[1] + .1, YZ.kapi, LEMAN_GIRIS); pos = w.pos;
      Object.assign(lp, { walk: w.walk, flip: false, expr: 'worried', look: .4, lookY: .2, armL: [30, 70], armR: [30, 70] });
      if (on('e1', t)) Object.assign(lp, { expr: t < fr('e1', .3) ? 'worried' : 'worried', lookY: t > fr('e1', .35) ? .35 : 0, look: .5 });
      if (t >= S('a4')) Object.assign(lp, { look: .7, expr: 'worried', lid: .1 });
      if (on('m2', t) && t > fr('m2', .5) || t > E('m2')) Object.assign(lp, { expr: 'smile', look: .9 });
    } else if (t < B('aksam')[0]) {                                               // bir ay sonra: daktilo başında, gösterişli
      Object.assign(lp, { expr: 'smug', look: -.3, lookY: .4, lid: .35, armR: [60 + Math.sin(t * 18) * 5, 70], armL: [60 + Math.cos(t * 18) * 5, 70] });
      if (t >= S('a5') - .1) Object.assign(lp, { look: -.8, lookY: 0, armR: [16, 8], armL: [16, 8], expr: on('a5', t) ? 'neutral' : 'smile' });
      if (on('e2', t)) Object.assign(lp, { expr: 'smile', lid: .3, armR: [90, 50] });
    } else if (t < SC(6)) {                                                       // gece
      pos = LEM_EL; Object.assign(lp, { look: -.7, expr: 'happy', armL: [75, 25] });
      if (t > B('gordu')[0] + 1.5) Object.assign(lp, { expr: 'surprised', look: -.95, blink: 0, armL: [16, 8], armR: [100, 30] });
      if (on('e3', t)) Object.assign(lp, { expr: 'surprised' });
      if (t >= S('a6')) Object.assign(lp, { expr: 'worried', look: -.9, armR: [16, 8], lookY: .3 });
      if (on('e4', t)) Object.assign(lp, { expr: 'angry', lid: .35, lookY: 0, look: -.9, armR: [60, 40] });
      if (t >= S('a7')) Object.assign(lp, { expr: 'worried', lookY: .4 });
    } else Object.assign(lp, { look: -.8, lookY: .5, expr: 'worried', lid: .3 });   // 6: başını eğmiş
    O.oyna(K, k, pos, cam, lp);
  }
}

function konak(t, cam, fr) {
  const { S, E, B, SC, on } = Z;
  const sabah = t < SC(7);
  const kimKonusuyor = Z.kim(t);
  const bakSevket = t >= B('bakis')[0] && t < S('n4');
  // ================= ALİ RIZA (sofranın başı) =================
  {
    const ap = { ...O.canli(Z, 'alirza', t), expr: 'neutral', look: .7, lid: .25 };
    if (sabah) {
      if (on('h1', t)) Object.assign(ap, { look: .9, expr: 'neutral', lid: .3 });
      if (on('a1', t)) Object.assign(ap, { expr: 'smile', look: .8, armR: [55, 40] });
      if (on('y1', t) || on('y2', t)) Object.assign(ap, { look: .55, lid: .35 });
      if (on('a13', t)) Object.assign(ap, { expr: 'neutral', look: .2, lid: .45 });
    } else {
      Object.assign(ap, { expr: 'neutral', lid: .45, look: .6, lookY: .3, propR: 'kasik', armR: [40, 60] });
      if (on('a11', t)) Object.assign(ap, { propR: null, armR: [16, 8], lookY: 0, look: .7 });
      if (t >= B('sessiz')[0] && t < S('h2')) Object.assign(ap, { propR: null, armR: [16, 8], lookY: .5, lid: .55 });
      if (t >= S('h2') && t < S('s1')) Object.assign(ap, { propR: null, armR: on('a12', t) ? [50, 40] : [16, 8], expr: on('h3', t) ? 'worried' : 'neutral', look: .85, lid: .3 });
      if (t >= S('s1')) Object.assign(ap, { propR: null, armR: [16, 8], look: .8, expr: on('s1', t) ? 'surprised' : 'neutral', lid: on('s1', t) ? 0 : .5 });
      if (bakSevket) Object.assign(ap, { look: .8, lookY: .35, lid: .55, expr: 'neutral' });
      if (t >= S('n4')) Object.assign(ap, { look: .2, lookY: .55, lid: .6, expr: 'worried' });
      if (t >= B('yaprak')[0] + 1.5) Object.assign(ap, { look: O.lerp(.2, 0, ramp(t, B('yaprak')[0] + 1.6, B('yaprak')[0] + 2.2)), lookY: .2, lid: .5, expr: 'neutral', blink: 0 });
    }
    O.oyna(K, 'alirza', KN.bas, cam, ap);
  }
  // ================= HAYRİYE (sofranın ucu) =================
  {
    const hp = { ...O.canli(Z, 'hayriye', t), expr: 'neutral', look: -.8, lid: .2 };
    if (sabah) {
      if (on('h1', t)) Object.assign(hp, { expr: 'worried', armR: [50, 40] });
      if (on('a1', t)) Object.assign(hp, { expr: t > fr('a1', .5) ? 'smile' : 'neutral' });
      if (on('h5', t)) Object.assign(hp, { expr: 'focused', armR: [60, 40] });
      if (t >= S('y1') && t < S('h5')) Object.assign(hp, { look: -.4, expr: 'smile' });
    } else {
      Object.assign(hp, { look: -.8, expr: 'neutral' });
      if (t >= B('sessiz')[0] && t < S('h2')) Object.assign(hp, { expr: 'surprised', blink: 0 });
      if (on('h2', t)) Object.assign(hp, { expr: 'angry', armR: [80, 30] });
      if (on('h3', t)) Object.assign(hp, { expr: 'angry', armR: [130, 25], armL: [60, 40], lid: .2 });
      if (t >= E('h3') && t < S('s1')) Object.assign(hp, { expr: 'angry' });
      if (t >= S('s1')) Object.assign(hp, { expr: on('s1', t) ? 'surprised' : 'happy', look: -.5, blink: on('s1', t) ? 0 : hp.blink });
      if (on('h4', t)) Object.assign(hp, { expr: 'proud', armR: [110, 30], look: -.6 });
      if (t >= S('n4')) Object.assign(hp, { expr: 'smile', look: -.5 });
    }
    O.oyna(K, 'hayriye', KN.uc, cam, hp);
  }
  // ================= ÇOCUKLAR (sofranın arkası: Fikret, Leyla, Necla, Şevket) =================
  const cocuk = (k, pos, base) => { const p = { ...O.canli(Z, k, t), expr: 'neutral', ...base }; return [k, pos, p]; };
  const L = [
    cocuk('fikret', KN.sofra1, { look: -.6, lid: .35 }),
    cocuk('leyla', KN.sofra2, { look: .3 }),
    cocuk('necla', KN.sofra3, { look: -.3 }),
    cocuk('sevket', KN.sofra4, { look: -.5 }),
  ];
  for (const [k, pos, p] of L) {
    // konuşana bak
    const kim = kimKonusuyor; const hedef = { A: -.9, H: .9, Y: k === 'fikret' ? .7 : -.4, S: .8 }[kim];
    if (hedef != null && !(k === 'leyla' && kim === 'Y') && !(k === 'sevket' && kim === 'S')) p.look = k === 'sevket' && kim === 'H' ? .8 : hedef;
    if (sabah) {
      if (k === 'leyla') { if (on('y1', t)) Object.assign(p, { expr: 'happy', look: -.8, armR: [60, 40] }); if (on('y2', t)) Object.assign(p, { expr: 'worried', look: .2, lookY: .3, lid: .4 }); }
      if (k === 'necla' && on('y2', t)) Object.assign(p, { expr: 'worried', look: -.7, bob: -Math.abs(Math.sin(t * 6)) * 6 });   // başıyla onaylar
      if (k === 'fikret' && on('a13', t)) Object.assign(p, { expr: 'worried', look: -.9 });
      if (k === 'sevket') Object.assign(p, { lid: .4 });
    } else {
      if (t >= B('sessiz')[0] && t < S('h2')) Object.assign(p, { expr: 'surprised', look: -.9, blink: 0 });
      if (k === 'leyla' && on('y3', t)) Object.assign(p, { expr: 'worried', look: -.8, armR: [70, 40] });
      if (k === 'fikret' && t >= S('h2') && t < S('s1')) Object.assign(p, { expr: 'worried', look: -.9 });
      if (k === 'sevket' && t >= S('h3') && t < S('s1')) Object.assign(p, { expr: 'worried', look: -.4, lid: .3 });
      if (k === 'sevket' && on('s1', t)) Object.assign(p, { expr: 'focused', look: 0, armR: [70, 40], armL: [40, 50] });
      if (bakSevket && k !== 'sevket') Object.assign(p, { look: k === 'fikret' ? .9 : .8, expr: k === 'fikret' ? 'neutral' : 'happy', lookY: 0 });
      if (k === 'sevket' && t >= S('h4') && t < S('s2')) Object.assign(p, { expr: 'smile', look: .7, blush: .6 });
      if (k === 'sevket' && on('s2', t)) Object.assign(p, { expr: 'smile', look: -.9, armR: [60, 40] });
      if (t >= S('n4') && k !== 'fikret') Object.assign(p, { look: k === 'sevket' ? .6 : .8, expr: 'happy' });
      if (t >= S('n4') && k === 'fikret') Object.assign(p, { look: -.9, expr: 'worried' });
    }
    O.oyna(K, k, pos, cam, p);
  }
}

export function overlay(g, t, ctx) {
  const { S, E, B, SC } = Z, H = ctx.H;
  O.ustKatman(g, t, ctx, {
    kanca: 'DÜRÜSTLÜK NEYE MAL OLUR?', bolum: 1,
    abone: [S('a1') + .3],
    aboneSon: [SC(8) + 1.8, (W, H) => [W / 2, H * (W > H ? .84 : .8)]],
    kartlar: [
      { t0: B('title')[0] + .1, t1: B('title')[1] - .05, cy: H * .27, lines: [['Yaprak Dökümü', 80, O.KART.baslik], ['1. Bölüm: İstifa', 44, O.KART.alt], ["Reşat Nuri Güntekin'in romanından", 28, O.KART.kaynak]] },
      { t0: SC(2) + .1, t1: S('n2') - .2, cy: H * .22, lines: [['BİRKAÇ HAFTA ÖNCE', 56, O.KART.soru]] },
      { t0: B('ay')[0] + .15, t1: B('ay')[1] + .2, lines: [['BİR AY SONRA', 72, O.KART.soru]] },
      { t0: B('aksam')[0] + .1, t1: B('aksam')[1] - .1, lines: [['O AKŞAM', 72, O.KART.soru]] },
      { t0: SC(6) + .05, t1: SC(6) + 1.6, cy: H * .22, lines: [['ERTESİ SABAH', 56, O.KART.soru]] },
      { t0: SC(8) + .3, t1: DUR, cy: H * .27, lines: [["Şevket'in maaşı", 50, O.KART.soru], ['bu evi kurtaracak mı?', 50, O.KART.soru], ['Bir sonraki bölümde', 32, O.KART.not], ['Evin Yeni Reisi', 66, O.KART.baslik]] },
    ],
  });
}
