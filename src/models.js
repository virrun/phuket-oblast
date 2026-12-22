import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const col = new THREE.Color();
export function paint(g, hex) {
  if (g.index) g = g.toNonIndexed();
  g.deleteAttribute('uv');
  col.set(hex);
  const n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
}
export const box = (w, h, d, x, y, z, c, rx = 0, ry = 0, rz = 0) => {
  const g = new THREE.BoxGeometry(w, h, d);
  if (rz) g.rotateZ(rz); if (rx) g.rotateX(rx); if (ry) g.rotateY(ry);
  g.translate(x, y, z); return paint(g, c);
};
const cyl = (a, b, h, s, x, y, z, c) => { const g = new THREE.CylinderGeometry(a, b, h, s); g.translate(x, y, z); return paint(g, c); };
const merge = (l) => mergeGeometries(l, false);

/* ---- пятиэтажка: 5 этажей, 4 квартиры на этаже ---- */
export const H = { w: 13, d: 6, floor: 2.3, base: 0.8, top: 0.8 + 5 * 2.3 };
export const flatPos = (i) => { // i = 0..19
  const f = Math.floor(i / 4), c = i % 4;
  return { x: (c - 1.5) * 3.2, y: H.base + f * H.floor + 1.25 };
};
export function houseBody() {
  const l = [box(H.w, H.top, H.d, 0, H.top / 2, 0, '#cdbb9b'), box(H.w + 0.5, 0.7, H.d + 0.5, 0, 0.35, 0, '#a99c88')];
  for (let f = 0; f < 5; f++) for (let c = 0; c < 4; c++) for (const s of [1, -1])
    l.push(box(3.05, 2.14, 0.12, (c - 1.5) * 3.2, H.base + f * H.floor + H.floor / 2, s * H.d / 2, (f + c) % 2 ? '#fff6e4' : '#f8ecd4'));
  // оконные рамы
  for (let i = 0; i < 20; i++) { const p = flatPos(i); for (const s of [1, -1]) l.push(box(1.85, 1.5, 0.12, p.x, p.y, s * (H.d / 2 + 0.05), '#ffffff')); }
  // подъезд
  l.push(box(1.15, 1.9, 0.3, 0, 0.95, H.d / 2 + 0.12, '#6b4a33'), box(1.9, 0.3, 1.8, 0, 0.15, H.d / 2 + 1, '#a99c88'));
  // крыша
  l.push(box(H.w - 0.4, 0.1, H.d - 0.4, 0, H.top + 0.05, 0, '#8d8478'), box(2.2, 1.3, 2.2, -3, H.top + 0.65, -0.6, '#e9dcc2'), box(1.4, 0.9, 1.4, 3.4, H.top + 0.5, 0.5, '#d8cbb1'));
  l.push(cyl(0.05, 0.05, 2.6, 4, 1, H.top + 1.3, -1, '#55606b'), box(1.3, 0.06, 0.06, 1, H.top + 2.2, -1, '#55606b'), box(0.9, 0.06, 0.06, 1, H.top + 1.8, -1, '#55606b'));
  return merge(l);
}
export function houseAccent() { // красится в цвет района
  const l = [], W = '#ffffff';
  for (let f = 1; f < 5; f++) for (const c of [0, 3]) l.push(box(2.5, 0.85, 0.95, (c - 1.5) * 3.2, H.base + f * H.floor + 0.42, H.d / 2 + 0.52, W));
  l.push(box(H.w + 0.2, 0.5, 0.2, 0, H.top + 0.2, H.d / 2, W), box(H.w + 0.2, 0.5, 0.2, 0, H.top + 0.2, -H.d / 2, W), box(0.2, 0.5, H.d, H.w / 2, H.top + 0.2, 0, W), box(0.2, 0.5, H.d, -H.w / 2, H.top + 0.2, 0, W));
  l.push(box(2.3, 0.2, 1.8, 0, 2.15, H.d / 2 + 0.95, W));
  return merge(l);
}
export const windowGeo = () => { const g = new THREE.BoxGeometry(1.6, 1.25, 0.1); g.deleteAttribute('uv'); return g; };
export function personInWindow() { // тело красится, голова отдельно
  const b = new THREE.BoxGeometry(0.72, 0.5, 0.06).toNonIndexed(); b.translate(0, -0.36, 0); b.deleteAttribute('uv');
  const h = new THREE.CircleGeometry(0.27, 10).toNonIndexed(); h.translate(0, 0.12, 0.03); h.deleteAttribute('uv');
  return { body: b, head: h };
}
export function houseOutline() {
  const p = [], a = (x1, y1, z1, x2, y2, z2) => p.push(x1, y1, z1, x2, y2, z2), w = H.w / 2, d = H.d / 2;
  for (let f = 0; f <= 5; f++) { const y = f ? H.base + f * H.floor : 0.1; a(-w, y, d, w, y, d); a(-w, y, -d, w, y, -d); a(-w, y, -d, -w, y, d); a(w, y, -d, w, y, d); }
  for (const x of [-w, w]) for (const z of [-d, d]) a(x, 0, z, x, H.top, z);
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
}
export function crane() {
  const Y = '#ffc21a', l = [box(2, 0.5, 2, 0, 0.25, 0, '#8d8478'), box(0.7, 17, 0.7, 0, 8.5, 0, Y), box(12, 0.6, 0.6, -4, 17, 0, Y), box(4, 0.6, 0.6, 3, 17, 0, Y), box(1.4, 1.2, 1, 4.2, 16.4, 0, '#5c646e'), box(1.1, 1.1, 1.1, 0, 15.8, 0.7, '#fff6e4')];
  l.push(box(0.08, 5, 0.08, -8, 14.4, 0, '#444444'), box(2.6, 1.7, 0.4, -8, 11.2, 0, '#f8ecd4'));
  return merge(l);
}
export function pit() { return merge([box(H.w + 1, 0.12, H.d + 1, 0, 0.06, 0, '#c99f63'), box(2.6, 0.7, 1.5, 4, 0.4, 5.2, '#d8cbb1'), box(1.8, 0.5, 1.2, -4.4, 0.3, 5, '#d9773f')]); }

/* ---- вилла ---- */
export function villa() {
  const l = [box(8.4, 0.3, 6.4, 0, 0.15, 0.6, '#e8d3a6'), box(5, 2.3, 3.4, -0.6, 1.45, -0.7, '#ffffff'), box(4.2, 1.3, 0.1, -0.6, 1.4, 1.03, '#57b9d8')];
  let r = new THREE.ConeGeometry(4.3, 1.9, 4); r.rotateY(Math.PI / 4); r.scale(1, 1, 0.76); r.translate(-0.6, 3.5, -0.7); l.push(paint(r, '#c4472f'));
  r = new THREE.ConeGeometry(2, 1.2, 4); r.rotateY(Math.PI / 4); r.scale(1, 1, 0.76); r.translate(-0.6, 4.7, -0.7); l.push(paint(r, '#dd6a3c'));
  l.push(box(4.4, 0.12, 2, -0.6, 0.34, 2.3, '#ffffff'), box(4, 0.14, 1.6, -0.6, 0.36, 2.3, '#2cc7e0'), box(0.7, 0.3, 1.6, 2.7, 0.45, 2.3, '#ffc21a'), box(0.7, 0.3, 1.6, 3.6, 0.45, 2.3, '#ffc21a'));
  return merge(l);
}
export function villaOutline() {
  const p = [], a = (...v) => p.push(...v), w = 2.6, d = 1.8, h = 2.3;
  a(-w, .1, d, w, .1, d, -w, .1, -d, w, .1, -d, -w, .1, -d, -w, .1, d, w, .1, -d, w, .1, d);
  a(-w, h, d, w, h, d, -w, h, -d, w, h, -d, -w, h, -d, -w, h, d, w, h, -d, w, h, d);
  for (const x of [-w, w]) for (const z of [-d, d]) a(x, 0, z, x, h, z, x, h, z, 0, h + 1.6, 0);
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
}
/* ---- пальма ---- */
export function palm() {
  const l = [];
  let x = 0, y = 0;
  for (let i = 0; i < 4; i++) { const g = new THREE.CylinderGeometry(0.2 - i * 0.02, 0.26 - i * 0.02, 1.5, 6); g.rotateZ(-0.07 * i); g.translate(x + 0.05 * i * i, y + 0.72, 0); l.push(paint(g, i % 2 ? '#8a5f3a' : '#9b6d45')); y += 1.4; x += 0.05 * i; }
  const tx = 0.62, ty = 5.7;
  for (let k = 0; k < 7; k++) {
    const g = new THREE.BufferGeometry(), v = [], seg = 5, L = 3, up = [];
    for (let s = 0; s <= seg; s++) { const t = s / seg; up.push([t * L, 0.75 * Math.sin(t * 2.1) - t * t * 1.75, 0.5 * Math.sin(Math.PI * (0.12 + t * 0.88))]); }
    for (let s = 0; s < seg; s++) { const [a, b, w] = up[s], [c, d, w2] = up[s + 1];
      for (const q of [1, -1]) { const A = [a, b, 0], B = [c, d, 0], C = [a, b - w * 0.35, q * w], D = [c, d - w2 * 0.35, q * w2];
        q > 0 ? v.push(...A, ...C, ...B, ...B, ...C, ...D) : v.push(...A, ...B, ...C, ...B, ...D, ...C); } }
    g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(v.length / 3 * 2), 2));
    g.rotateY(k / 7 * Math.PI * 2 + 0.2); g.translate(tx, ty, 0); l.push(paint(g, k % 2 ? '#2f9e52' : '#3fb35f'));
  }
  l.push(cyl(0.16, 0.16, 0.3, 6, tx + 0.25, ty - 0.2, 0.15, '#6b4a2d'), cyl(0.16, 0.16, 0.3, 6, tx - 0.2, ty - 0.2, -0.2, '#6b4a2d'));
  return merge(l);
}
export function walker() {
  const b = new THREE.CylinderGeometry(0.28, 0.4, 1.05, 7).toNonIndexed(); b.translate(0, 0.75, 0); b.deleteAttribute('uv');
  const h = new THREE.SphereGeometry(0.33, 8, 6).toNonIndexed(); h.translate(0, 1.55, 0); h.deleteAttribute('uv');
  return { body: b, head: h };
}
/* ---- лонгтейл ---- */
export function boat() {
  const l = [box(6, 0.7, 1.5, 0, 0.5, 0, '#9b5b32'), box(6.1, 0.18, 1.6, 0, 0.85, 0, '#ffc21a')];
  l.push(box(2.6, 0.45, 0.9, 4, 1.05, 0, '#9b5b32', 0, 0, 0.45), box(1.6, 0.3, 0.5, 5.6, 2.2, 0, '#9b5b32', 0, 0, 0.95));
  l.push(box(0.5, 0.35, 0.7, 5.5, 1.9, 0, '#e8436f'), box(0.35, 0.3, 0.75, 5.7, 2.3, 0, '#ffd23f'), box(0.3, 0.3, 0.7, 5.85, 2.65, 0, '#2f9e52'));
  l.push(box(3, 0.12, 1.7, -0.6, 2.3, 0, '#e8436f')); for (const x of [-2, 0.8]) for (const z of [-0.7, 0.7]) l.push(box(0.1, 1.5, 0.1, x, 1.55, z, '#6b4a33'));
  l.push(box(3.4, 0.1, 0.1, -4.4, 0.9, 0, '#55606b', 0, 0, 0.3));
  return merge(l);
}
export function playground() { // горка, качели, песочница
  const l = [box(12, 0.1, 5, 0, 0.05, 0, '#f3d79c'), box(2.4, 0.35, 2.4, 4, 0.2, 0, '#e0402f'), box(2, 0.37, 2, 4, 0.21, 0, '#ffe3a0')];
  l.push(box(1.1, 0.2, 1.1, -4.4, 2, 0, '#1f7fc4'), box(3.3, 0.14, 0.9, -2.5, 1.1, 0, '#ffc21a', 0, 0, -0.6)); for (const x of [-4.9, -3.9]) for (const z of [-0.5, 0.5]) l.push(box(0.14, 2.9, 0.14, x, 1.45, z, '#e0402f'));
  l.push(box(3.4, 0.14, 0.14, 0.9, 2.6, 0, '#1f9e63')); for (const x of [-0.8, 2.6]) for (const z of [-0.7, 0.7]) l.push(box(0.14, 2.7, 0.14, x, 1.3, z * 0.6, '#1f9e63', z * 0.35));
  for (const x of [0.2, 1.6]) l.push(box(0.8, 0.1, 0.4, x, 0.8, 0, '#e0402f'), box(0.05, 1.8, 0.05, x - 0.35, 1.7, 0, '#555555'), box(0.05, 1.8, 0.05, x + 0.35, 1.7, 0, '#555555'));
  return merge(l);
}
export function stele() {
  const l = [cyl(7.5, 8.2, 0.8, 24, 0, 0.4, 0, '#e8d3a6'), cyl(6, 6.4, 0.5, 24, 0, 1, 0, '#d8cbb1')];
  l.push(box(15, 5.4, 1, 0, 5.2, 0, '#fff6e4'), box(0.9, 5, 0.9, -5.4, 3, -0.2, '#cdbb9b'), box(0.9, 5, 0.9, 5.4, 3, -0.2, '#cdbb9b'));
  l.push(box(1.6, 14, 1.4, -8.4, 7.6, 0, '#0b4a82'), box(1.9, 0.5, 1.7, -8.4, 14.7, 0, '#ffc21a'));
  const s = new THREE.CylinderGeometry(1.7, 1.7, 0.5, 20); s.rotateX(Math.PI / 2); s.translate(-8.4, 16.4, 0); l.push(paint(s, '#ffc21a'));
  return merge(l);
}

/* ---- мозаики на торцах ---- */
function tiles(ctx, W, HH, fn) { // мозаика: рисуем по кусочкам смальты
  const s = 8, r = mul(7);
  for (let y = 0; y < HH; y += s) for (let x = 0; x < W; x += s) {
    const c = new THREE.Color(fn((x + s / 2) / W, (y + s / 2) / HH, r)), k = (r() - 0.5) * 0.1;
    c.offsetHSL(0, 0, k); ctx.fillStyle = '#' + c.getHexString(); ctx.fillRect(x + 0.7, y + 0.7, s - 1.2, s - 1.2);
  }
}
export const mul = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const circ = (x, y, cx, cy, r) => Math.hypot((x - cx) * 0.5, y - cy) < r * 0.5;
const ell = (x, y, cx, cy, a, b) => ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1;
const sea = (x, y) => (Math.sin(x * 14 + y * 60) > 0.5 ? '#e8f7f2' : y > 0.88 ? '#0b4a82' : '#1797c4');
export const mosaics = [
  (x, y) => { // солнце над морем
    const dx = (x - 0.5) * 0.5, dy = y - 0.34, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
    if (y > 0.66) return sea(x, y);
    if (r < 0.1) return '#ffc21a'; if (r < 0.12) return '#fff6e4';
    return Math.sin(a * 12) > 0.1 && r < 0.36 ? '#f08a24' : '#d8442f'; },
  (x, y) => { // слон
    if (y > 0.84) return '#2f9e52';
    if (ell(x, y, 0.3, 0.45, 0.16, 0.1)) return ell(x, y, 0.3, 0.45, 0.1, 0.06) ? '#f3a6b5' : '#7fa6c9';
    if (ell(x, y, 0.42, 0.44, 0.2, 0.11) || ell(x, y, 0.62, 0.58, 0.32, 0.13)) return circ(x, y, 0.45, 0.42, 0.035) ? '#0b2f52' : '#a9c8e3';
    if ((x > 0.38 && x < 0.52 || x > 0.74 && x < 0.88) && y > 0.6 && y < 0.84) return '#a9c8e3';
    if (x > 0.14 && x < 0.27 && y > 0.5 && y < 0.76 || (x > 0.05 && x < 0.27 && y > 0.7 && y < 0.76)) return '#a9c8e3';
    return circ(x, y, 0.72, 0.18, 0.13) ? '#ffc21a' : (Math.floor(y * 9) % 2 ? '#e8436f' : '#f0597f'); },
  (x, y) => { // пальма
    if (y > 0.78) return y > 0.84 ? sea(x, y) : '#f6d9a0';
    const t = 0.52 + 0.1 * Math.sin((0.78 - y) * 3);
    const dx = x - 0.6, dy = y - 0.33, a = Math.atan2(dy, dx * 0.5), r = Math.hypot(dx * 0.5, dy + dx * dx * -0.5);
    if (r < 0.24 && Math.sin(a * 7 + 1) > -0.15) return '#1f8a4c';
    if (Math.abs(x - t) < 0.055 && y > 0.33) return Math.floor(y * 40) % 2 ? '#7a4d2a' : '#9b6d45';
    return circ(x, y, 0.24, 0.16, 0.12) ? '#fff6e4' : '#ffc21a'; },
  (x, y) => { // рыба
    const yy = y - 0.46 - 0.02 * Math.sin(x * 8);
    if (ell(x, yy, 0.45, 0, 0.32, 0.14)) return circ(x, yy, 0.26, -0.03, 0.035) ? '#0b2f52' : (Math.sin(x * 34) > 0.2 ? '#ffc21a' : '#f08a24');
    if (x > 0.72 && x < 0.95 && Math.abs(yy) < (x - 0.7) * 0.55) return '#d8442f';
    return y < 0.16 ? '#8fe0ea' : Math.sin(x * 10 + y * 44) > 0.72 ? '#8fe0ea' : '#0f6fa6'; },
  (x, y) => { // лодка-лонгтейл
    if (y > 0.7) return sea(x, y);
    const k = 0.62 - 0.55 * Math.max(0, x - 0.6) ** 1.1;
    if (x > 0.08 && y > k && y < k + 0.11) return x > 0.84 ? '#e8436f' : '#8a4b26';
    if (x > 0.2 && x < 0.6 && y > 0.45 && y < 0.49) return '#d8442f';
    if ((Math.abs(x - 0.24) < 0.02 || Math.abs(x - 0.56) < 0.02) && y > 0.48 && y < 0.63) return '#6b4a33';
    return circ(x, y, 0.36, 0.22, 0.15) ? '#fff6e4' : (y < 0.12 ? '#6f5bb5' : y < 0.3 ? '#e8436f' : y < 0.48 ? '#f08a24' : '#ffc21a'); },
];
export function mosaicTexture(i) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d');
  x.fillStyle = '#efe4cc'; x.fillRect(0, 0, 128, 256); tiles(x, 128, 256, mosaics[i]);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function steleTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 360; const x = c.getContext('2d');
  x.fillStyle = '#0b4a82'; x.fillRect(0, 0, 1024, 360); x.strokeStyle = '#ffc21a'; x.lineWidth = 10; x.strokeRect(16, 16, 992, 328);
  x.fillStyle = '#fff6e4'; x.textAlign = 'center'; x.font = '900 128px Golos, sans-serif';
  x.fillText('Пхукетская', 512, 155, 940); x.fillText('область', 512, 275, 940);
  x.fillStyle = '#ffc21a'; x.font = '600 38px Golos, sans-serif'; x.fillText('Подписка = прописка', 512, 325);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
