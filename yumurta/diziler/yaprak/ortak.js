// Yaprak Dökümü: dizinin ortak dosyası. Mekânlar, oyuncular, zaman çizelgesi, kamera planları, ışık ve üst katman.
// Her bölümün story.js dosyası bunu kullanır (örnek: stories/yaprak-b01/story.js). Başka bölümde de işe yarayacak her yeni
// dekor ya da yardımcı BURAYA eklenir. Dönem: Cumhuriyet'in ilk yılları, İstanbul. Televizyon dizisinden hiçbir şey yok.
//
// Mekânlar (dünya koordinatı x ile ayrılır; kamera bir mekândan ötekine 'whip' ya da 'cut' ile geçer):
//   KONAK    x ≈ 0    Bağlarbaşı'ndaki ahşap konağın salonu: arkada cumba penceresi (bahçe) ve altında sedir, ortada uzun sofra,
//                     sağ köşede duvar saati, sol duvarda giriş kapısı, sofranın üstünde asma gaz lambası.
//   YAZIHANE x ≈ 100  Muzaffer Bey'in şirketi: solda Ali Rıza Bey'in küçük masası (hesap defteri), ortada Muzaffer'in büyük masası,
//                     sağ önde Leman'ın daktilo masası, arkada demir kasa ve şehir penceresi, sol duvarda buzlu camlı kapı.
import * as THREE from 'three';
import { woodTex, carpetTex, tileTex, painted, flat, rng } from '/engine/src/paint.js';
import { flap, blinkAt, PLUM, TOON_PROPS } from '/engine/src/toon.js';
import { OrguToon } from '/engine/src/orgu.js';
import { smoother } from '/engine/src/camera.js';
import { holedWall, vistaMat, nightCityTex, dayGardenTex } from '/engine/src/vista.js';
import * as UK from '/lib/dizi.js';
import { LOOK, SPK, NAMES, COLORS, ALT } from './kadro.js';
export { LOOK, SPK, NAMES, COLORS, OrguToon as TOON };
export const FONT = UK.FONT;
export const DIZI = 'YAPRAK DÖKÜMÜ';

const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const DEG = Math.PI / 180;
export const SET_X = { konak: 0, yazihane: 100 };
export const ramp = (t, a, b) => smoother((t - a) / (b - a));
export const lerp = (a, b, k) => a + (b - a) * k;
export const clamp01 = x => Math.max(0, Math.min(1, x));
export const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;

// ---------------------------------------------------------------- yardımcılar
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Sphere|Torus|Lathe/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
  });
}
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
// keçe duvar kâğıdı: dönem desenli (küçük çiçek motifi) ve dikiş çizgisi
function duvarKagidi(base, motif, { rep = [1, 1], dash = '#ffffff' } = {}) {
  const t = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h);
    c.fillStyle = motif; for (let y = 16; y < h; y += 64) for (let x = (y / 64 % 2) * 32 + 16; x < w; x += 64) {
      c.beginPath(); for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2; c.ellipse(x + Math.cos(a) * 7, y + Math.sin(a) * 7, 6, 4, a, 0, 6.29); } c.fill();
    }
    c.strokeStyle = dash; c.globalAlpha = .22; c.lineWidth = 3; c.setLineDash([10, 9]); for (let x = 0; x < w; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
    c.setLineDash([]); c.globalAlpha = .06; for (let i = 0; i < 400; i++) { c.fillStyle = i % 2 ? '#000' : '#fff'; c.fillRect(Math.random() * w, Math.random() * h, 2, 2); }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return painted(t);
}
function yaziTex(text, { w = 512, h = 160, bg = '#2a2a4a', fg = '#ffe9b0', font = 'Poppins', size = 92, border = '#ffe9b0' } = {}) {
  return canvasTex(w, h, (c) => {
    c.fillStyle = bg; c.fillRect(0, 0, w, h);
    c.strokeStyle = border; c.lineWidth = 6; c.setLineDash([16, 12]); c.strokeRect(14, 14, w - 28, h - 28); c.setLineDash([]);
    c.fillStyle = fg; c.font = `700 ${size}px ${font}, "Arial Black", sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, w / 2, h / 2 + 4);
  });
}
const box = (g, sx, sy, sz, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m); b.position.set(x, y, z); g.add(b); return b; };
const cyl = (g, r0, r1, h, x, y, z, m, seg = 20) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), m); b.position.set(x, y, z); g.add(b); return b; };
const ball = (g, r, x, y, z, m) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), m); b.position.set(x, y, z); g.add(b); return b; };
// asma gaz lambası: pirinç gövde, opal cam küre, sıcak ışık
function gazLambasi(g, L, x, y, z, { power = 3.6, range = 7, cord = .7, shadow = true } = {}) {
  const c = cyl(g, .01, .01, cord, x, y + .25 + cord / 2, z, flat('#3a2a1a'), 4); c.userData.noShadow = true;
  const b = cyl(g, .1, .14, .12, x, y + .16, z, flat('#c9963e')); b.userData.noShadow = true;
  const gl = ball(g, .16, x, y, z, new THREE.MeshBasicMaterial({ color: HDR(2.3, 1.75, .9) })); gl.userData.noShadow = true;
  const pl = new THREE.PointLight('#ffc27a', power, range, 1.5); pl.position.set(x, y - .1, z);
  if (shadow) { pl.castShadow = true; pl.shadow.mapSize.set(1024, 1024); pl.shadow.bias = -.003; pl.shadow.radius = 4; }
  L.add(pl); return { pos: V(x + g.position.x, y - .1, z), light: pl, glass: gl };
}
// masa lambası (yazıhane): yeşil camlı banker lambası
function masaLambasi(g, L, x, y, z, { power = 2.2, range = 4 } = {}) {
  cyl(g, .07, .09, .03, x, y + .015, z, flat('#c9963e')); cyl(g, .012, .012, .26, x, y + .15, z, flat('#c9963e'), 6);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.06, .14, .1, 16, 1, true), flat('#2f7a4a', { side: THREE.DoubleSide })); sh.position.set(x, y + .3, z); sh.userData.noShadow = true; g.add(sh);
  const bulb = ball(g, .04, x, y + .27, z, new THREE.MeshBasicMaterial({ color: HDR(2.2, 1.8, 1.0) })); bulb.userData.noShadow = true;
  const pl = new THREE.PointLight('#ffd08a', power, range, 1.6); pl.position.set(x, y + .22, z + .05); L.add(pl);
  return { light: pl, bulb };
}
// sandalye (dönem: Viyana tipi eğme sandalye)
function sandalye(g, x, z, ry = 0, col = '#6a3a22') {
  const s = new THREE.Group(); s.position.set(x, 0, z); s.rotation.y = ry; g.add(s); const m = flat(col);
  box(s, .44, .05, .42, 0, .46, 0, m); for (const [dx, dz] of [[-.18, -.17], [.18, -.17], [-.18, .17], [.18, .17]]) box(s, .035, .46, .035, dx, .23, dz, m);
  box(s, .04, .62, .04, -.19, .78, -.19, m); box(s, .04, .62, .04, .19, .78, -.19, m);
  const r = new THREE.Mesh(new THREE.TorusGeometry(.19, .02, 6, 18, Math.PI), m); r.position.set(0, 1.08, -.19); s.add(r);
  return s;
}

// ---------------------------------------------------------------- KONAK (x = 0)
export const KONAK = {
  // sofranın arkası (soldan sağa), sofranın başı (sol uç) ve ucu (sağ uç)
  sofra1: [-.35, 0, -2.25], sofra2: [.35, 0, -2.25], sofra3: [1.05, 0, -2.25], sofra4: [1.75, 0, -2.25],
  bas: [-1.3, 0, -1.55], uc: [2.65, 0, -1.55], kapi: [-3.95, 0, .55], kapiIci: [-3.1, 0, .35], on: [.6, 0, .4], pencere: [.65, 0, -2.9],
};
export const SOFRA = [.65, .76, -1.55];          // sofranın orta noktası (üstü)
function buildKonak(scene, K) {
  const g = new THREE.Group(); scene.add(g); const L = new THREE.Group(); scene.add(L);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(9, 8.5), painted(woodTex({ base: '#8a5a36', plank: 48, rep: [8, 8] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = .5; g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 2.6), painted(carpetTex({ base: '#9a2a32', band: '#e0b050', rows: 3 }))); rug.rotation.x = -Math.PI / 2; rug.position.set(.65, .006, -1.55); g.add(rug);
  const wp = (rx, ry) => duvarKagidi('#e8d8b0', '#b8905a', { rep: [rx, ry] });
  const back = holedWall(9, 3.2, [-.65, .95, 1.95, 2.55], wp(9 / 1.6, 3.2 / 1.6)); back.position.set(0, 0, -3.5); g.add(back);
  // cumba penceresi: bahçe (gündüz) ya da gece; ahşap kafesli pervaz, tül ve kadife perde
  K.dyn.vista = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 1.8), vistaMat(dayGardenTex({ seed: 41 }), { yaw: Math.PI, az: Math.PI / 2, el: [-8 * DEG, 30 * DEG], gain: 1.05 }));
  K.dyn.vista.position.set(.65, 1.75, -3.62); g.add(K.dyn.vista);
  K.dyn.vistaGun = K.dyn.vista.material; K.dyn.vistaGece = vistaMat(nightCityTex({ seed: 44 }), { yaw: Math.PI, az: Math.PI / 2, el: [-8 * DEG, 30 * DEG], gain: 1.1 });
  const fr = flat('#f2ead8'); for (const [sx, sy, x, y] of [[2.7, .1, .65, 2.6], [2.7, .12, .65, .9], [.1, 1.7, -.7, 1.75], [.1, 1.7, 2.0, 1.75], [.05, 1.6, .2, 1.75], [.05, 1.6, 1.1, 1.75], [2.6, .04, .65, 2.05]]) box(g, sx, sy, .12, x, y, -3.46, fr);
  box(g, 2.9, .06, .28, .65, .86, -3.36, flat('#d8ccb4'));
  const tul = new THREE.Mesh(new THREE.PlaneGeometry(.9, 1.7), new THREE.MeshLambertMaterial({ color: '#fbf6ea', transparent: true, opacity: .45 })); tul.position.set(-.3, 1.75, -3.38); tul.userData.noShadow = true; g.add(tul);
  const perde = flat('#2f5a4a'); for (const s of [-1, 1]) { const c = box(g, .45, 2.1, .06, .65 + s * 1.62, 1.6, -3.36, perde); c.userData.noShadow = true; }
  box(g, 3.8, .05, .05, .65, 2.72, -3.34, flat('#5e3a26'));
  // sedir pencerenin altında (yeşil kadife), yastıklar
  box(g, 3.0, .36, .6, .65, .18, -3.1, flat('#2f5a4a')); for (const [x, c] of [[-.45, '#c8963e'], [.65, '#9a2a32'], [1.75, '#c8963e']]) { const k = box(g, .55, .42, .14, x, .55, -3.32, flat(c)); k.rotation.x = -.2; }
  // ahşap lambri, süpürgelik
  const ws = painted(woodTex({ base: '#6a3e22', plank: 64, vertical: true, rep: [6, 1] })), rail = flat('#4a2a18');
  for (const [w, x, z, ry] of [[8.5, 4.45, .5, -Math.PI / 2], [8.5, -4.45, .5, Math.PI / 2]]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, 1.0), ws); p.position.set(x, .5, z); p.rotation.y = ry; g.add(p);
    const r = box(g, w, .05, .07, x, 1.02, z, rail); r.rotation.y = ry;
  }
  for (const x of [-2.7, 3.2]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.0), ws); p.position.set(x, .5, -3.44); g.add(p); box(g, 2.6, .05, .07, x, 1.02, -3.42, rail); }
  const right = new THREE.Mesh(new THREE.PlaneGeometry(8.5, 3.2), wp(8.5 / 1.6, 3.2 / 1.6)); right.position.set(4.5, 1.6, .5); right.rotation.y = -Math.PI / 2; g.add(right);
  const left = new THREE.Mesh(new THREE.PlaneGeometry(8.5, 3.2), wp(8.5 / 1.6, 3.2 / 1.6)); left.position.set(-4.5, 1.6, .5); left.rotation.y = Math.PI / 2; g.add(left);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(9, 8.5), painted(woodTex({ base: '#b88a5a', plank: 40, rep: [10, 1] }))); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 3.2, .5); g.add(ceil);
  // uzun sofra: beyaz örtü, tabaklar, ekmek, sürahi; sandalyeler arka tarafta ve uçlarda
  const tw = painted(woodTex({ base: '#7a4a2a' }));
  box(g, 3.2, .06, 1.0, .65, .74, -1.55, tw); for (const [dx, dz] of [[-1.5, -.42], [1.5, -.42], [-1.5, .42], [1.5, .42]]) box(g, .07, .72, .07, .65 + dx, .36, -1.55 + dz, flat('#4a2a18'));
  const ortu = box(g, 3.3, .012, 1.12, .65, .775, -1.55, flat('#f6f0e2')); ortu.userData.noShadow = true;
  for (const s of [-1, 1]) { const e = box(g, 3.3, .22, .012, .65, .67, -1.55 + s * .56, flat('#f0e8d6')); e.userData.noShadow = true; }
  for (const x of [-.35, .35, 1.05, 1.75]) { cyl(g, .14, .12, .02, x, .79, -1.85, flat('#fbf8f0')); cyl(g, .05, .04, .09, x + .2, .83, -1.75, flat('#d8e8f0')); }
  for (const z of [-1.55]) { cyl(g, .14, .12, .02, -.6, .79, z, flat('#fbf8f0')); cyl(g, .14, .12, .02, 1.9, .79, z, flat('#fbf8f0')); }
  cyl(g, .1, .08, .26, .65, .92, -1.5, flat('#c8e0e8')); { const e = new THREE.Mesh(new THREE.CapsuleGeometry(.09, .3, 4, 8), flat('#d8a04a')); e.rotation.z = Math.PI / 2; e.position.set(.15, .86, -1.35); g.add(e); }
  ball(g, .07, 1.25, .86, -1.35, flat('#e04a3a')); ball(g, .07, 1.38, .86, -1.3, flat('#f2a03a'));
  for (const x of [-.35, .35, 1.05, 1.75]) sandalye(g, x, -2.15, 0);
  // duvar saati (sağ köşe), duvarda çerçeveli manzara resmi, büfe, giriş kapısı (sol duvar)
  box(g, .55, 2.0, .38, 3.75, 1.0, -3.1, painted(woodTex({ base: '#5a3018', vertical: true })));
  const kadran = new THREE.Mesh(new THREE.CircleGeometry(.2, 32), new THREE.MeshBasicMaterial({ map: canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#f6efe0'; c.beginPath(); c.arc(w / 2, h / 2, w / 2, 0, 6.29); c.fill(); c.fillStyle = '#3a2418'; for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; c.fillRect(w / 2 + Math.cos(a) * 48 - 3, h / 2 + Math.sin(a) * 48 - 3, 6, 6); } }), color: HDR(.9, .88, .82) }));
  kadran.position.set(3.75, 1.65, -2.9); g.add(kadran);
  K.dyn.akrep = box(g, .02, .1, .01, 3.75, 1.69, -2.885, flat('#2a1a10')); K.dyn.yelkovan = box(g, .015, .15, .01, 3.75, 1.715, -2.88, flat('#2a1a10'));
  K.dyn.sarkac = new THREE.Group(); K.dyn.sarkac.position.set(3.75, 1.3, -2.9); g.add(K.dyn.sarkac); { const r = box(K.dyn.sarkac, .02, .55, .02, 0, -.28, 0, flat('#c9963e')); ball(K.dyn.sarkac, .07, 0, -.58, 0, flat('#e0b050')); r.userData.noShadow = true; }
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(1.2, .8), new THREE.MeshBasicMaterial({ map: canvasTex(300, 200, (c, w, h) => { c.fillStyle = '#f6efe0'; c.fillRect(0, 0, w, h); const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9ac0d8'); gr.addColorStop(.6, '#e8d8b0'); c.fillStyle = gr; c.fillRect(16, 16, w - 32, h - 32); c.fillStyle = '#4a6a8a'; c.fillRect(16, h * .62, w - 32, h * .2); c.fillStyle = '#6a7a5a'; c.beginPath(); c.moveTo(16, h * .62); c.lineTo(w * .3, h * .4); c.lineTo(w * .55, h * .62); c.fill(); c.strokeStyle = '#8a5a2a'; c.lineWidth = 16; c.strokeRect(0, 0, w, h); }), color: HDR(.82, .8, .76) }));
  pic.position.set(4.46, 1.95, -1.2); pic.rotation.y = -Math.PI / 2; g.add(pic);
  box(g, .5, .95, 1.6, 4.2, .475, -1.2, painted(woodTex({ base: '#5a3018' }))); cyl(g, .1, .08, .3, 4.2, 1.1, -1.5, flat('#2f5a7a')); cyl(g, .12, .12, .06, 4.2, .98, -.9, flat('#c9963e'));
  K.dyn.kapi = new THREE.Group(); K.dyn.kapi.position.set(-4.44, 0, .05); g.add(K.dyn.kapi);
  box(K.dyn.kapi, .06, 2.2, 1.0, 0, 1.1, .5, painted(woodTex({ base: '#5a3018', plank: 96, vertical: true })));
  for (const y of [.6, 1.6]) box(K.dyn.kapi, .02, .7, .7, .04, y, .5, flat('#4a2810'));
  ball(K.dyn.kapi, .045, .06, 1.05, .88, flat('#e0b050'));
  for (const [sy, sz, y, z] of [[.1, 1.2, 2.25, .55], [2.3, .1, 1.15, 1.1], [2.3, .1, 1.15, 0]]) box(g, .1, sy, sz, -4.42, y, z, flat('#4a2a18'));
  const sapka = cyl(g, .03, .03, 1.8, -4.1, .9, 1.7, flat('#4a2a18')); ball(g, .13, -4.05, 1.72, 1.78, flat('#2a2a3a'));
  // bahçeden düşen yaprak (yaprak(K, t0, t)): pencerenin önünde süzülür
  K.dyn.yaprak = new THREE.Mesh(new THREE.CircleGeometry(.09, 5), new THREE.MeshBasicMaterial({ color: HDR(1.3, .7, .2), side: THREE.DoubleSide })); K.dyn.yaprak.scale.set(1, 1.6, 1); K.dyn.yaprak.visible = false; g.add(K.dyn.yaprak);
  // ışıklar: serin dolgu, sofranın üstünde gaz lambası, pencereden güneş ya da ay
  L.add(new THREE.HemisphereLight('#c4b8e0', '#5a4a4a', 1.5));
  K.dyn.konakLamba = gazLambasi(g, L, .65, 2.25, -1.55, { cord: .6, power: 3.2 });
  const kose = gazLambasi(g, L, -3.2, 2.1, -2.9, { cord: .4, power: 1.8, shadow: false });
  K.dyn.gunes = new THREE.DirectionalLight('#ffe2b0', 2.2); K.dyn.gunes.position.set(1, 5, -9); K.dyn.gunes.target.position.set(.6, 0, -1); K.dyn.gunes.castShadow = true; K.dyn.gunes.shadow.mapSize.set(1024, 1024);
  Object.assign(K.dyn.gunes.shadow.camera, { left: -6, right: 6, top: 5, bottom: -2, near: 1, far: 20 }); L.add(K.dyn.gunes); L.add(K.dyn.gunes.target);
  K.dyn.ay = new THREE.DirectionalLight('#8aa0ff', 0); K.dyn.ay.position.set(1, 4, -9); K.dyn.ay.target.position.set(.6, 0, 0); L.add(K.dyn.ay); L.add(K.dyn.ay.target);
  K.sets.konak = { g, L, keys: [K.dyn.konakLamba.pos, kose.pos] };
  shadows(g);
}

// ---------------------------------------------------------------- YAZIHANE (x = 100)
export const YAZIHANE = {
  ali: [-1.7, 0, -1.75], aliOn: [-1.7, 0, -.5], muz: [1.35, 0, -2.35], muzOn: [1.35, 0, -1.05], muzYan: [.45, 0, -1.6],
  leman: [3.15, 0, -.95], lemanOn: [2.3, 0, -.35], kapi: [-3.95, 0, .45], kapiIci: [-3.1, 0, .25], orta: [0, 0, -.6], on: [0, 0, .5],
};
function buildYazihane(scene, K) {
  const g = new THREE.Group(); g.position.x = 100; scene.add(g); const L = new THREE.Group(); L.position.x = 100; scene.add(L);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(9, 7.5), painted(tileTex({ a: '#3a5a4a', b: '#e8dcc0', ink: '#2a3a30', rep: [9, 7.5] }))); fl.rotation.x = -Math.PI / 2; fl.position.z = .3; g.add(fl);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.2), painted(carpetTex({ base: '#2a3a6a', band: '#c9963e', rows: 2 }))); rug.rotation.x = -Math.PI / 2; rug.position.set(1.3, .006, -1.6); g.add(rug);
  const wp = (rx, ry) => duvarKagidi('#9ab0a0', '#7a907e', { rep: [rx, ry], dash: '#e8f0e0' });
  const back = holedWall(9, 3.4, [-3.4, 1.0, -1.2, 2.7], wp(9 / 1.6, 3.4 / 1.6)); back.position.set(0, 0, -3.0); g.add(back);
  K.dyn.yzVista = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 1.9), vistaMat(dayGardenTex({ seed: 47 }), { yaw: Math.PI, az: Math.PI / 2, el: [-5 * DEG, 30 * DEG], gain: 1.0 }));
  K.dyn.yzVista.position.set(-2.3, 1.85, -3.12); g.add(K.dyn.yzVista);
  K.dyn.yzGun = K.dyn.yzVista.material; K.dyn.yzGece = vistaMat(nightCityTex({ seed: 48 }), { yaw: Math.PI, az: Math.PI / 2, el: [-5 * DEG, 30 * DEG], gain: 1.15 });
  const fr = flat('#e8e0cc'); for (const [sx, sy, x, y] of [[2.4, .1, -2.3, 2.72], [2.4, .1, -2.3, .98], [.1, 1.8, -3.45, 1.85], [.1, 1.8, -1.15, 1.85], [.05, 1.75, -2.3, 1.85], [2.3, .04, -2.3, 2.2]]) box(g, sx, sy, .1, x, y, -2.96, fr);
  for (const s of [-1, 1]) { const c = box(g, .36, 2.0, .05, -2.3 + s * 1.38, 1.75, -2.9, flat('#7a2a32')); c.userData.noShadow = true; }
  const ws = painted(woodTex({ base: '#4e3020', plank: 64, vertical: true, rep: [6, 1] }));
  for (const [w, x, z, ry] of [[7.5, 4.45, .3, -Math.PI / 2], [7.5, -4.45, .3, Math.PI / 2]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, 1.0), ws); p.position.set(x, .5, z); p.rotation.y = ry; g.add(p); }
  { const p = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 1.0), ws); p.position.set(1.8, .5, -2.94); g.add(p); }
  const right = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 3.4), wp(7.5 / 1.6, 3.4 / 1.6)); right.position.set(4.5, 1.7, .3); right.rotation.y = -Math.PI / 2; g.add(right);
  const left = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 3.4), wp(7.5 / 1.6, 3.4 / 1.6)); left.position.set(-4.5, 1.7, .3); left.rotation.y = Math.PI / 2; g.add(left);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(9, 7.5), flat('#d8d0bc')); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 3.4, .3); g.add(ceil);
  // Muzaffer'in büyük masası: koyu ceviz, yeşil deri yüzey, mürekkep hokkası, telefon değil; masa lambası
  const ceviz = painted(woodTex({ base: '#4a2a16' }));
  box(g, 2.0, .76, .9, 1.35, .38, -1.6, ceviz); box(g, 2.06, .04, .96, 1.35, .78, -1.6, flat('#2f5a3a'));
  box(g, .5, .9, .5, 1.35, .45, -2.55, flat('#6a2a22')); box(g, .56, .7, .1, 1.35, 1.2, -2.78, flat('#6a2a22'));   // deri koltuk
  cyl(g, .05, .06, .06, 1.95, .83, -1.45, flat('#2a2a3a')); box(g, .5, .03, .36, .95, .81, -1.5, flat('#f6efe0'));
  K.dyn.muzLamba = masaLambasi(g, L, 1.95, .8, -1.85);
  // Ali Rıza Bey'in küçük masası: açık hesap defteri, hokka, divit
  box(g, 1.3, .74, .7, -1.7, .37, -1.1, painted(woodTex({ base: '#7a5032' }))); box(g, 1.34, .03, .74, -1.7, .755, -1.1, flat('#6a4428'));
  K.dyn.defter = new THREE.Group(); K.dyn.defter.position.set(-1.75, .78, -1.05); g.add(K.dyn.defter);
  for (const s of [-1, 1]) { const p = box(K.dyn.defter, .3, .012, .42, s * .155, 0, 0, flat('#f6efe0')); p.rotation.z = -s * .05; }
  box(K.dyn.defter, .62, .006, .44, 0, -.008, 0, flat('#7a2a22'));
  cyl(g, .04, .05, .07, -1.25, .8, -1.2, flat('#1a1a2a')); sandalye(g, -1.7, -1.6, 0, '#4a2a16');
  K.dyn.aliLamba = masaLambasi(g, L, -2.2, .77, -1.3, { power: 1.6 });
  // Leman'ın daktilo masası (sağ ön): siyah daktilo
  box(g, 1.1, .72, .6, 3.15, .36, -.4, painted(woodTex({ base: '#7a5032' }))); sandalye(g, 3.15, -.95, 0, '#4a2a16');
  const dak = new THREE.Group(); dak.position.set(3.15, .73, -.4); g.add(dak);
  box(dak, .44, .1, .32, 0, .05, 0, flat('#1a1a22')); box(dak, .4, .06, .14, 0, .13, -.1, flat('#22222a')); cyl(dak, .035, .035, .5, 0, .2, -.14, flat('#2a2a30'), 12).rotation.z = Math.PI / 2;
  const kagit = box(dak, .22, .22, .005, 0, .3, -.15, flat('#fbf8f0')); kagit.rotation.x = -.2;
  for (let i = 0; i < 3; i++) for (let j = 0; j < 8; j++) ball(dak, .012, -.15 + j * .043, .11, .04 + i * .04, flat('#e8e0cc'));
  // demir kasa (arka sağ), dosya dolabı, şapkalık, buzlu camlı kapı (sol duvar) ve tabela
  box(g, .8, 1.1, .7, 3.6, .55, -2.55, flat('#3a4a3a')); cyl(g, .12, .12, .04, 3.6, .7, -2.19, flat('#c9963e')).rotation.x = Math.PI / 2; box(g, .7, .05, .02, 3.6, .3, -2.19, flat('#c9963e'));
  box(g, .9, 1.9, .45, -.1, .95, -2.72, painted(woodTex({ base: '#5a3a22', vertical: true }))); for (let i = 0; i < 4; i++) box(g, .8, .02, .02, -.1, .4 + i * .42, -2.49, flat('#c9963e'));
  cyl(g, .03, .03, 1.8, -4.05, .9, 1.4, flat('#3a2a1a')); ball(g, .14, -4.0, 1.75, 1.45, flat('#2a2a38'));
  K.dyn.yzKapi = new THREE.Group(); K.dyn.yzKapi.position.set(-4.44, 0, -.05); g.add(K.dyn.yzKapi);
  box(K.dyn.yzKapi, .06, 2.2, 1.0, 0, 1.1, .5, painted(woodTex({ base: '#4a2a16', plank: 96, vertical: true })));
  const buzlu = new THREE.Mesh(new THREE.PlaneGeometry(.7, .9), new THREE.MeshBasicMaterial({ map: canvasTex(140, 180, (c, w, h) => { c.fillStyle = '#d8e4e0'; c.fillRect(0, 0, w, h); c.globalAlpha = .25; for (let i = 0; i < 900; i++) { c.fillStyle = i % 2 ? '#ffffff' : '#9ab0a8'; c.fillRect(Math.random() * w, Math.random() * h, 3, 3); } }), color: HDR(1.0, 1.0, .95) }));
  buzlu.position.set(.035, 1.5, .5); buzlu.rotation.y = Math.PI / 2; K.dyn.yzKapi.add(buzlu);
  ball(K.dyn.yzKapi, .045, .06, 1.05, .88, flat('#e0b050'));
  for (const [sy, sz, y, z] of [[.1, 1.2, 2.25, .45], [2.3, .1, 1.15, 1.0], [2.3, .1, 1.15, -.1]]) box(g, .1, sy, sz, -4.42, y, z, flat('#3a2210'));
  const tabela = new THREE.Mesh(new THREE.PlaneGeometry(1.6, .32), new THREE.MeshBasicMaterial({ map: yaziTex('MUZAFFER TİCARETHANESİ', { w: 1024, h: 205, size: 72, bg: '#1e3a2a', fg: '#f2d48a', border: '#c9963e' }), color: HDR(.95, .93, .88) }));
  tabela.position.set(1.35, 2.75, -2.93); g.add(tabela);
  // ışıklar
  K.dyn.yzHemi = new THREE.HemisphereLight('#b4c4d8', '#5a5048', 1.5); L.add(K.dyn.yzHemi);
  K.dyn.yzLamba = gazLambasi(g, L, .6, 2.5, -1.2, { cord: .5, power: 2.8 });
  K.dyn.yzGunes = new THREE.DirectionalLight('#ffe8c0', 2.0); K.dyn.yzGunes.position.set(-6, 5, -8); K.dyn.yzGunes.target.position.set(0, 0, -1); K.dyn.yzGunes.castShadow = true; K.dyn.yzGunes.shadow.mapSize.set(1024, 1024);
  Object.assign(K.dyn.yzGunes.shadow.camera, { left: -6, right: 6, top: 5, bottom: -2, near: 1, far: 20 }); L.add(K.dyn.yzGunes); L.add(K.dyn.yzGunes.target);
  K.sets.yazihane = { g, L, keys: [K.dyn.yzLamba.pos, V(100 + 1.95, 1.1, -1.8), V(100 - 2.2, 1.1, -1.3)] };
  shadows(g);
}

// ---------------------------------------------------------------- ELDE TUTULANLAR (propR / propL)
// 2B çizilir (karakter kartının içinde), elin etrafında; yeni bir eşya gerekiyorsa buraya ekle.
TOON_PROPS.mektup = (g, x, y, s) => { g.save(); g.translate(x, y - 36); g.rotate(-.1 * s); g.fillStyle = '#fbf6ea'; g.strokeStyle = PLUM; g.lineWidth = 5;
  g.beginPath(); g.roundRect(-58, -38, 116, 76, 6); g.fill(); g.stroke(); g.beginPath(); g.moveTo(-58, -38); g.lineTo(0, 6); g.lineTo(58, -38); g.stroke();
  g.fillStyle = '#9a2a32'; g.beginPath(); g.arc(0, 6, 9, 0, 6.29); g.fill(); g.restore(); };
TOON_PROPS.defter = (g, x, y, s) => { g.save(); g.translate(x, y - 46); g.rotate(-.08 * s); g.fillStyle = '#7a2a22'; g.strokeStyle = PLUM; g.lineWidth = 5;
  g.beginPath(); g.roundRect(-50, -60, 100, 120, 6); g.fill(); g.stroke(); g.fillStyle = '#e0b050'; g.fillRect(-30, -40, 60, 14); g.restore(); };
TOON_PROPS.gozluk = (g, x, y, s) => { g.save(); g.translate(x, y - 22); g.fillStyle = '#3a2a3a'; g.strokeStyle = PLUM; g.lineWidth = 5;
  g.beginPath(); g.roundRect(-44, -16, 88, 32, 14); g.fill(); g.stroke(); g.fillStyle = '#c9963e'; g.fillRect(-6, -18, 12, 6); g.restore(); };
TOON_PROPS.sapka = (g, x, y, s) => { g.save(); g.translate(x, y - 30); g.fillStyle = '#2a2a38'; g.strokeStyle = PLUM; g.lineWidth = 5;
  g.beginPath(); g.ellipse(0, 18, 62, 14, 0, 0, 6.29); g.fill(); g.stroke(); g.beginPath(); g.roundRect(-38, -30, 76, 50, 16); g.fill(); g.stroke();
  g.fillStyle = '#6a2a32'; g.fillRect(-38, 6, 76, 10); g.restore(); };
TOON_PROPS.kasik = (g, x, y, s) => { g.save(); g.translate(x, y - 20); g.rotate(-.5 * s); g.fillStyle = '#d8d8e0'; g.strokeStyle = PLUM; g.lineWidth = 4;
  g.beginPath(); g.roundRect(-4, -50, 8, 50, 3); g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, -58, 10, 14, 0, 0, 6.29); g.fill(); g.stroke(); g.restore(); };

// ---------------------------------------------------------------- KUR (story.setup içinde)
export async function kur(ctx, { kim = Object.keys(LOOK) } = {}) {
  await UK.hazirla();
  const { scene } = ctx; scene.background = new THREE.Color('#1a1626');
  const K = { cast: {}, sets: {}, dyn: {}, ctx, where: 'konak' };
  buildKonak(scene, K); buildYazihane(scene, K);
  for (const k of kim) K.cast[k] = new OrguToon(LOOK[k], scene);
  return K;
}
export const sure = (ctx, tail = .4) => Math.ceil((ctx.timeline.total + tail) * 30) / 30;

// ---------------------------------------------------------------- ZAMAN
export function zaman(ctx) {
  const T = ctx.timeline; if (!T) throw new Error('voice/timeline.json yok: önce tools/kopru.py çalıştır');
  const L = {}; for (const l of T.lines) L[l.id] = l;
  const need = id => { if (!L[id]) throw new Error('replik yok: ' + id); return L[id]; };
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return {
    T, L, total: T.total,
    S: id => need(id).start, E: id => need(id).end,
    B: n => { if (!T.beats[n]) throw new Error('vuruş yok: ' + n); return T.beats[n]; },
    SC: n => { if (T.scenes[n] == null) throw new Error('sahne yok: ' + n); return T.scenes[n]; },
    on: (id, t) => t >= need(id).start && t < need(id).end,
    kim: t => (T.lines.find(l => t >= l.start && t < l.end) || {}).spk || null,
    agiz: (spk, t) => flap((ctx.env && ctx.env[spk]) || [], t, ctx.fps),
    W: (w, n = 1) => { let k = 0; for (const x of ctx.words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('kelime yok: ' + w); },
  };
}

// ---------------------------------------------------------------- MEKÂN, OYUNCU, CANLILIK
export function mekan(K, where) {
  K.where = where;
  for (const [k, s] of Object.entries(K.sets)) { s.g.visible = k === where; s.L.visible = k === where; }
  for (const c of Object.values(K.cast)) c.hide();
}
export const mekanOf = cam => cam.position.x < 50 ? 'konak' : 'yazihane';
// konak kapısı ve yazıhane kapısı: k 0 kapalı .. 1 açık (içeri doğru döner)
export function kapi(K, k) { K.dyn.kapi.rotation.y = 1.45 * clamp01(k); }
export function yzKapi(K, k) { K.dyn.yzKapi.rotation.y = 1.45 * clamp01(k); }
// konak: gündüz (k = 1) ya da akşam (k = 0): pencere manzarası, güneş, ay, lambanın gücü
export function konakGun(K, k) {
  K.dyn.vista.material = k > .5 ? K.dyn.vistaGun : K.dyn.vistaGece;
  K.dyn.gunes.intensity = 2.2 * k; K.dyn.ay.intensity = 1.0 * (1 - k);
  K.dyn.konakLamba.light.intensity = k > .5 ? 1.6 : 3.6;
  K.tint = k > .5 ? [1.05, 1.02, .97] : [1.0, .96, .92];
}
// yazıhane: gündüz ya da gece (gece: yalnızca masa lambaları, Ali Rıza'nınki sönük)
export function yazihaneGun(K, k, { aliLamba = 1 } = {}) {
  K.dyn.yzVista.material = k > .5 ? K.dyn.yzGun : K.dyn.yzGece;
  K.dyn.yzGunes.intensity = 2.0 * k; K.dyn.yzLamba.light.intensity = k > .5 ? 2.0 : .35;
  K.dyn.yzLamba.glass.material.color = k > .5 ? HDR(2.3, 1.75, .9) : HDR(.5, .4, .25);
  K.dyn.muzLamba.light.intensity = k > .5 ? .6 : 3.4; K.dyn.aliLamba.light.intensity = (k > .5 ? .4 : 1.2) * aliLamba;
  if (K.dyn.yzHemi) K.dyn.yzHemi.intensity = k > .5 ? 1.5 : .75;
  K.yzTint = k > .5 ? [1.03, 1.02, .98] : [.92, .94, 1.04];
}
// duvar saatinin sarkacı ve akrebi (saat 0..12)
export function saat(K, t, h = 8) {
  K.dyn.sarkac.rotation.z = Math.sin(t * Math.PI) * .18;
  K.dyn.akrep.rotation.z = -h / 12 * Math.PI * 2; K.dyn.yelkovan.rotation.z = -((h % 1) * Math.PI * 2);
}
// pencerenin önünden süzülen yaprak: t0'da başlar, 2,4 sn sürer
export function yaprak(K, t0, t) {
  const u = (t - t0) / 2.4, y = K.dyn.yaprak; y.visible = u > 0 && u < 1; if (!y.visible) return;
  y.position.set(.2 + u * 1.0 + Math.sin(u * 9) * .25, 2.4 - u * 1.9, -3.25); y.rotation.set(Math.sin(u * 7) * .8, u * 6, Math.sin(u * 11) * .6);
}
const KOD = Object.fromEntries(Object.entries(SPK).map(([s, k]) => [k, s]));
const SEED = { alirza: 3, hayriye: 7, sevket: 11, fikret: 13, leyla: 17, necla: 19, ayse: 23, ferhunde: 29, muzaffer: 31, leman: 37, leman2: 37 };
// Konuşma ve nefes: göz kırpma, ağız (yalnızca kendi repliğinde), konuşurken hafif baş sallama ve kol hareketi.
// Dram dizisi: hareketler küçük ve ağır; sahnedeki ifade ve pozu bunun üstüne yaz: { ...canli(...), expr: 'worried' }
export function canli(Z, k, t, { swaps = [] } = {}) {
  const kk = ALT[k] || k, spk = KOD[kk], sd = SEED[k] || 1, m = spk ? Z.agiz(spk, t) : 0, talking = spk && Z.kim(t) === spk;
  return {
    blink: blinkAt(t, sd, swaps, 30), mouth: m,
    tilt: talking ? Math.sin(t * 2.2 + sd) * 2.5 : Math.sin(t * .8 + sd) * 1.0,
    bob: -Math.abs(Math.sin(t * (talking ? 4.5 : 1.5) + sd)) * (talking ? 4 : 2),
    armR: talking ? [22 + Math.sin(t * 2.6 + sd) * 10, 30 + Math.sin(t * 3.7) * 12] : [16, 8], armL: [16, 8],
    jiggleT: t, jiggle: k === 'muzaffer' ? .4 : 0,
  };
}
export function oyna(K, k, pos, cam, p = {}, { scale = 1, pitch = 0 } = {}) {
  const c = K.cast[k], s = K.sets[K.where], ox = SET_X[K.where];
  const tint = K.where === 'yazihane' ? (K.yzTint || [1, 1, 1]) : (K.tint || [1, 1, 1]);
  c.show(); c.place(pos[0] + ox, pos[1], pos[2], cam, tint, scale, pitch);
  let best = s.keys[0], d = 1e9; for (const q of s.keys) { const e = Math.hypot(q.x - pos[0] - ox, q.z - pos[2]); if (e < d) { d = e; best = q; } } c.castFrom(best);
  c.draw({ ...ISIK[K.where], ...p });
  return c;
}
const ISIK = {
  konak: { lit: 1, rim: { color: '#ffc27a', a: .35 } },
  yazihane: { lit: -1, rim: { color: '#ffd08a', a: .3 } },
};
export function yuru(t, t0, t1, a, b, { adim = 2.2 } = {}) {
  const u = clamp01((t - t0) / (t1 - t0)), e = smoother(u);
  const pos = a.map((v, i) => v + (b[i] - v) * e), moving = u > 0 && u < 1;
  const dist = Math.hypot(b[0] - a[0], b[2] - a[2]);
  return { pos, walk: moving ? e * dist * adim * Math.PI : null, flip: b[0] < a[0], lean: moving ? 2 : 0, moving };
}

// ---------------------------------------------------------------- KAMERA PLANLARI
const PLAN = {
  'konak.genis': [[.65, 1.9, 4.2], [.65, 1.15, -2.0], 58], 'konak.sofra': [[.7, 1.5, 1.5], [.7, 1.15, -2.1], 48], 'konak.pencere': [[1.9, 2.3, 0], [.4, 1.9, -3.5], 46],
  'konak.kapi': [[-1.4, 1.5, 2.0], [-3.9, 1.15, .45], 48], 'konak.saat': [[2.9, 1.55, -1.1], [3.75, 1.5, -2.9], 40],
  'yazihane.genis': [[.2, 1.85, 4.0], [.2, 1.2, -1.8], 58], 'yazihane.patron': [[1.25, 1.5, 1.2], [1.3, 1.25, -2.3], 46], 'yazihane.ali': [[-1.5, 1.45, 1.0], [-1.75, 1.15, -1.8], 46],
  'yazihane.kapi': [[-1.6, 1.5, 2.1], [-3.9, 1.2, .3], 50], 'yazihane.daktilo': [[2.4, 1.45, 1.6], [3.1, 1.1, -.8], 46],
};
export function plan(ad, ctx, { dx = 0, dz = 0, fov = null } = {}) {
  const P = PLAN[ad]; if (!P) throw new Error('plan yok: ' + ad);
  const ox = SET_X[ad.split('.')[0]], f = fov || P[2];
  return { pos: [P[0][0] + ox + dx, P[0][1], P[0][2] + dz], look: [P[1][0] + ox + dx, P[1][1], P[1][2] + dz], fov: ctx.LAND ? f * .78 : f };
}
// bir karakterin yakın planı (uzak 3.0: baş ve gövde; 2.3: yüz; 3.8: boydan)
export function yakin(where, pos, ctx, { h = 1.35, uzak = 3.0, yan = .35, fov = 40 } = {}) {
  const ox = SET_X[where];
  return { pos: [pos[0] + ox + yan, h, pos[2] + uzak], look: [pos[0] + ox, h - .18, pos[2]], fov: ctx.LAND ? fov * .8 : fov };
}
export function ikili(where, a, b, ctx, { h = 1.4, uzak = 3.6, fov = 44 } = {}) {
  const ox = SET_X[where], mx = (a[0] + b[0]) / 2, mz = (a[2] + b[2]) / 2;
  return { pos: [mx + ox, h, mz + uzak], look: [mx + ox, h - .2, mz], fov: ctx.LAND ? fov * .8 : fov };
}

// ---------------------------------------------------------------- GÖRÜNTÜ AYARI (frame() dönüşü)
export function bak(K, cam, cp, { odak = 2.6, blur = true } = {}) {
  const p = cam.position.clone().add(V(0, 0, -1).applyQuaternion(cam.quaternion).multiplyScalar(odak));
  const gece = K.where === 'yazihane' ? K.dyn.yzGunes.intensity < .5 : K.dyn.gunes.intensity < .5;
  const look = { focus: cam.position.distanceTo(p), coc: 4.5, range: 2.2, sat: gece ? 1.12 : 1.2, lift: gece ? [.08, .07, .13] : [.1, .09, .12], bloom: gece ? 1.0 : .8, vignette: gece ? .34 : .24 };
  look.tint = gece ? [.98, .96, 1.02] : [1.03, 1.0, .96]; look.blur = blur && cp.moving > .15 ? 12 : 0;
  return look;
}

// ---------------------------------------------------------------- ÜST KATMAN (story.overlay)
export function ustKatman(g, t, ctx, o) {
  const { W, H } = ctx;
  if (o.kanca) UK.kancaYazisi(g, t, W, H, o.kanca);
  if (t > (o.etiketBas ?? 2.2) && o.bolum) UK.etiket(g, W, H, `${DIZI} · ${o.bolum}. BÖLÜM`, Math.min(1, (t - (o.etiketBas ?? 2.2)) / .3));
  for (const k of o.kartlar || []) UK.kartAc(g, t, k.t0, k.t1, W, H, k.lines, { cy: k.cy });
  for (const a of o.abone || []) UK.abone(g, t, a, W, H);
  if (o.aboneSon) UK.abone(g, t, o.aboneSon[0], W, H, o.aboneSon[1] ? o.aboneSon[1](W, H) : null);
}
export const KART = { baslik: '#f2c86a', alt: '#faf6ea', soru: '#ffd23f', not: '#c8c0e0', kaynak: '#d8d0c0' };
