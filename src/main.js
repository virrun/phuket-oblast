import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import * as M from './models.js';

const RAW = 'https://raw.githubusercontent.com/virrun/phuket-oblast/main/data/state.json';
const PER = 20; // квартир в доме
const COLORS = { tiktok: '#12a79d', youtube: '#e0402f', instagram: '#d23c86', telegram: '#2a86d6' };
const GEN = { tiktok: 'Тиктокина', youtube: 'Ютубинска', instagram: 'Инстаграда', telegram: 'Телеграмска' };
const $ = (s) => document.querySelector(s);
const plural = (n, a, b, c) => { const d = n % 10, h = n % 100; return d === 1 && h !== 11 ? a : d > 1 && d < 5 && (h < 12 || h > 14) ? b : c; };
const fmt = (n) => n.toLocaleString('ru-RU');
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const FILM = location.hash === '#film';

let state, isles = [], byId = {};

async function load() {
  const q = new URLSearchParams(location.search).get('state');
  const get = async (u) => { const r = await fetch(u, { cache: 'no-store' }); if (!r.ok) throw 0; return r.json(); };
  if (q) return get(q);
  const local = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
  const all = (await Promise.allSettled([get('data/state.json'), local ? Promise.reject() : get(RAW)])).filter((r) => r.status === 'fulfilled').map((r) => r.value);
  if (!all.length) throw new Error('no data');
  return all.sort((a, b) => (a.updated < b.updated ? 1 : -1))[0];
}
const today = () => { // день проекта по времени Пхукета
  const now = new Date(Date.now() + 7 * 3600e3), s = new Date(state.start + 'T00:00:00Z');
  return Math.max(0, Math.floor((now - s) / 864e5));
};

/* ================= СЦЕНА ================= */
let renderer, scene, camera, controls, sun, winMesh, pick, sea, people, boats, tween, need = true;
const V = new THREE.Vector3(), MX = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(1, 1, 1), C = new THREE.Color();
const mat = (x, y, z, ry = 0, s = 1, rz = 0) => { V.set(x, y, z); Q.setFromEuler(E.set(0, ry, rz)); S.setScalar(s); return MX.compose(V, Q, S); };

function plan(d, k) { // раскладка одного острова
  const rnd = M.mul(k * 977 + 13), built = Math.max(1, Math.ceil(d.subs / PER)), full = d.subs > 0 && d.subs % PER === 0;
  const n = built + 1, cells = [], K = Math.ceil(Math.sqrt(n)) + 1;
  for (let i = -K; i <= K; i++) for (let j = -K; j <= K; j++) cells.push([i * 18, j * 20, Math.hypot(i * 15, j * 20) + (j < 0 ? 0.1 : 0) + (i < 0 ? 0.05 : 0)]);
  cells.sort((a, b) => a[2] - b[2]); const use = cells.slice(0, n);
  const cx = use.reduce((s, c) => s + c[0], 0) / n, cz = use.reduce((s, c) => s + c[1], 0) / n;
  const slots = use.map((c) => ({ x: c[0] - cx, z: c[1] - cz }));
  const back = slots.reduce((m, s, i) => (s.z < slots[m].z - 1 || (Math.abs(s.z - slots[m].z) < 1 && s.x > slots[m].x) ? i : m), 0); slots.push(slots.splice(back, 1)[0]); // стройка всегда сзади, чтобы кран не закрывал дома
  const core = Math.max(...slots.map((s) => Math.hypot(Math.abs(s.x) + 6.5, Math.abs(s.z) + 4))) + 3;
  const plots = [], want = d.villas + 3; let ring = 0;
  while (plots.length < want) { const r = core + 6 + ring * 11, m = Math.floor(2 * Math.PI * r / 13);
    for (let i = 0; i < m && plots.length < want; i++) { const a = Math.PI / 2 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * (2 * Math.PI / m) + (ring % 2 ? 0.3 : 0) + 0.42; plots.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, a }); } ring++; }
  const R = core + 6 + (ring - 1) * 11 + 9;
  return { d, k, rnd, built, full, slots, core, plots, R, x: 0, z: 0, ph: rnd() * 6 };
}
const edge = (is, a) => is.R * (1 + 0.045 * Math.sin(3 * a + is.ph) + 0.03 * Math.sin(5 * a + is.ph * 2));

function landGeo(is, inset, h, bevel) {
  const sh = new THREE.Shape(), N = 72;
  for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2, r = edge(is, -a) - inset - (inset > 4 ? 0.7 * Math.sin(a * 9 + is.ph) : 0); i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const g = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: true, bevelSize: bevel, bevelThickness: 0.35, bevelSegments: 2 });
  g.rotateX(-Math.PI / 2); g.translate(is.x, 0, is.z); return g;
}
const GY = 1.75; // уровень травы

function build() {
  isles = state.districts.map((d, k) => plan(d, k)); byId = Object.fromEntries(isles.map((i) => [i.d.id, i]));
  const dir = [[-1, 1], [1, 1], [1, -1], [-1, -1]]; let f = 1;
  for (let t = 0; t < 60; t++) {
    isles.forEach((is, i) => { const q = (is.R + 17) * f; is.x = dir[i % 4][0] * q * 0.76; is.z = dir[i % 4][1] * q * 0.72; });
    let ok = true; for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) if (isles[i] && isles[j] && Math.hypot(isles[i].x - isles[j].x, isles[i].z - isles[j].z) < isles[i].R + isles[j].R + 9) ok = false;
    for (const is of isles) if (Math.hypot(is.x, is.z) < is.R + 13) ok = false;
    if (ok) break; f *= 1.04;
  }
  const lam = (o) => new THREE.MeshLambertMaterial({ vertexColors: true, ...o });
  const add = (m, cast = true, rec = true) => { m.castShadow = cast; m.receiveShadow = rec; scene.add(m); return m; };
  const inst = (g, m, n, cast, rec) => { const o = new THREE.InstancedMesh(g, m, Math.max(1, n)); o.count = n; o.frustumCulled = false; return add(o, cast, rec); };

  // земля
  for (const is of isles) {
    add(new THREE.Mesh(landGeo(is, 0, 0.55, 1.3), new THREE.MeshLambertMaterial({ color: '#f3d79c' })), false);
    add(new THREE.Mesh(landGeo(is, 5.2, 1.05, 0.5), new THREE.MeshLambertMaterial({ color: '#79c267' })), false);
  }
  for (const is of isles) { // дорожка по кругу, дворы и площадка
    const pm = new THREE.MeshLambertMaterial({ color: '#efd9a6' }), ring = add(new THREE.Mesh(new THREE.RingGeometry(is.core + 0.3, is.core + 3.1, 72).rotateX(-Math.PI / 2), pm), false); ring.position.set(is.x, GY + 0.03, is.z);
    for (const s of is.slots) { const y = add(new THREE.Mesh(new THREE.PlaneGeometry(14, 3.4).rotateX(-Math.PI / 2), pm), false); y.position.set(is.x + s.x, GY + 0.025, is.z + s.z + 5.6); }
    const g = add(new THREE.Mesh(M.playground(), lam())); g.position.set(is.x, GY, is.z + is.core - 5);
  }
  // дома
  const nb = isles.reduce((s, i) => s + i.built, 0), flats = nb * PER;
  const body = inst(M.houseBody(), lam(), nb), acc = inst(M.houseAccent(), lam(), nb);
  winMesh = inst(M.windowGeo(), new THREE.MeshBasicMaterial(), flats * 2, false, false);
  const pg = M.personInWindow(), subs = isles.reduce((s, i) => s + i.d.subs, 0);
  const pb = inst(pg.body, new THREE.MeshBasicMaterial(), subs, false, false), ph = inst(pg.head, new THREE.MeshBasicMaterial({ color: '#7a4a2c' }), subs, false, false);
  const mos = M.mosaics.map((_, i) => inst(new THREE.PlaneGeometry(5.3, 10.9), new THREE.MeshLambertMaterial({ map: M.mosaicTexture(i) }), nb * 2, false));
  const mc = mos.map(() => 0), cloth = ['#e0402f', '#1f7fc4', '#7a4fc2', '#1f9e63', '#e8762c', '#d23c86'];
  pick = []; let h = 0, w = 0, p = 0;
  for (const is of isles) {
    is.houses = [];
    for (let b = 0; b < is.built; b++) {
      const s = is.slots[b], X = is.x + s.x, Z = is.z + s.z, no = b + 1;
      body.setMatrixAt(h, mat(X, GY, Z)); acc.setMatrixAt(h, mat(X, GY, Z)); acc.setColorAt(h, C.set(COLORS[is.d.id])); h++;
      const mi = (is.k * 2 + b) % mos.length;
      mos[mi].setMatrixAt(mc[mi]++, mat(X + M.H.w / 2 + 0.07, GY + 6.6, Z, Math.PI / 2)); mos[mi].setMatrixAt(mc[mi]++, mat(X - M.H.w / 2 - 0.07, GY + 6.6, Z, -Math.PI / 2));
      is.houses.push({ no, x: X, z: Z, used: Math.min(PER, Math.max(0, is.d.subs - b * PER)) });
      for (let i = 0; i < PER; i++) {
        const n = b * PER + i + 1, live = n <= is.d.subs, f = M.flatPos(i);
        for (const sd of [1, -1]) { winMesh.setMatrixAt(w, mat(X + f.x, GY + f.y, Z + sd * (M.H.d / 2 + 0.12))); winMesh.setColorAt(w, C.set(live ? '#ffcf5a' : '#8cc6ea')); pick[w++] = { is, n }; }
        if (live) { const m = mat(X + f.x + (is.rnd() - 0.5) * 0.4, GY + f.y - 0.02, Z + M.H.d / 2 + 0.21); pb.setMatrixAt(p, m); ph.setMatrixAt(p, m); pb.setColorAt(p, C.set(cloth[Math.floor(is.rnd() * cloth.length)])); p++; }
      }
    }
  }
  mos.forEach((m, i) => { m.count = mc[i]; });
  // стройка следующего дома
  const cg = M.crane(), pt = M.pit(), og = M.houseOutline(), vg = M.villaOutline();
  const dash = new THREE.LineDashedMaterial({ color: '#ffffff', dashSize: 0.8, gapSize: 0.55 }), line = (g, x, z, ry = 0) => { const l = new THREE.LineSegments(g, dash); l.computeLineDistances(); l.position.set(x, GY, z); l.rotation.y = ry; scene.add(l); };
  for (const is of isles) { const s = is.slots[is.built], X = is.x + s.x, Z = is.z + s.z; is.site = { x: X, z: Z };
    const a = add(new THREE.Mesh(pt, lam())); a.position.set(X, GY, Z); line(og, X, Z);
    const c = add(new THREE.Mesh(cg, lam())); c.position.set(X + 5, GY, Z - 5.4); c.rotation.y = 0.35; }
  // виллы
  const vil = inst(M.villa(), lam(), isles.reduce((s, i) => s + i.d.villas, 0)); let v = 0;
  for (const is of isles) is.plots.forEach((q, i) => { const X = is.x + q.x, Z = is.z + q.z, ry = Math.PI / 2 - q.a; i < is.d.villas ? vil.setMatrixAt(v++, mat(X, GY - 0.1, Z, ry, 0.95)) : line(vg, X, Z, ry); });
  // пальмы: 6 своих + по одной за комментарий
  const pc = isles.map((i) => 7 + Math.min(500, i.d.palms)), pal = inst(M.palm(), lam({ side: THREE.DoubleSide }), pc.reduce((a, b) => a + b, 6)); let t = 0;
  isles.forEach((is, i) => { for (let j = 0; j < pc[i]; j++) { const a = j * 2.39996 + is.ph, r = j < 7 ? edge(is, a) - 3.2 : edge(is, a) - 2.6 - is.rnd() * Math.min(6, is.R - is.core); pal.setMatrixAt(t++, mat(is.x + Math.cos(a) * r, j < 7 ? 0.7 : 0.8, is.z + Math.sin(a) * r, is.rnd() * 6.3, 0.85 + is.rnd() * 0.45)); } });
  for (let j = 0; j < 6; j++) { const a = j / 6 * 6.283 + 0.5; pal.setMatrixAt(t++, mat(Math.cos(a) * 6.9, 0.6, Math.sin(a) * 6.9 - 0.4, a, 0.75)); }
  // стела
  add(new THREE.Mesh(M.stele(), lam())).rotation.y = 0;
  const sm = new THREE.MeshLambertMaterial({ map: M.steleTexture() });
  for (const s of [1, -1]) { const q = add(new THREE.Mesh(new THREE.PlaneGeometry(14.4, 5.06), sm), false); q.position.set(0, 5.2, s * 0.53); if (s < 0) q.rotation.y = Math.PI; }
  // люди на берегу
  const wg = M.walker(), list = [];
  for (const is of isles) {
    const nk = is.d.nicks || {}, ids = Array.from({ length: is.d.subs }, (_, i) => i + 1).sort((a, b) => (nk[b] ? 1 : 0) - (nk[a] ? 1 : 0) || a - b).slice(0, 150);
    ids.forEach((n, i) => list.push({ is, n, a: (i * 2.39996 + is.ph) % 6.283, r: is.core + 0.5 + is.rnd() * 2.4, v: (is.rnd() < 0.5 ? -1 : 1) * (0.7 + is.rnd() * 0.8), o: is.rnd() * 9, p: new THREE.Vector3(is.x, GY, is.z) }));
  }
  people = { list, b: inst(wg.body, new THREE.MeshLambertMaterial(), list.length, true), h: inst(wg.head, new THREE.MeshLambertMaterial({ color: '#c98a5e' }), list.length, false) };
  list.forEach((q, i) => people.b.setColorAt(i, C.set(cloth[Math.floor(q.is.rnd() * cloth.length)])));
  // лодки
  const far = Math.max(...isles.map((i) => Math.hypot(i.x, i.z) + i.R)); const bg = M.boat();
  boats = [0, 1, 2].map((i) => { const m = add(new THREE.Mesh(bg, lam()), false, false); return { m, a: i * 2.1 + 0.9, r: far + 9 + i * 4, v: (i % 2 ? -1 : 1) * 1.7 }; });
  // море
  const cs = [...isles.map((i) => new THREE.Vector4(i.x, i.z, i.R, i.ph)), new THREE.Vector4(0, 0, 8.6, 0)];
  sea = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: { t: { value: 0 }, c: { value: cs }, far: { value: far } },
    vertexShader: 'varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `precision highp float; varying vec2 p; uniform float t,far; uniform vec4 c[5];
      void main(){ float d=1e5; for(int i=0;i<5;i++){ vec2 q=p-c[i].xy; float a=atan(q.y,q.x); float k=i<4?1.:0.; float r=c[i].z*(1.+k*(.045*sin(3.*a+c[i].w)+.03*sin(5.*a+c[i].w*2.))); d=min(d,length(q)-r); }
        vec3 deep=vec3(.045,.50,.70), mid=vec3(.09,.68,.80), sh=vec3(.50,.90,.86);
        vec3 k=mix(sh,mid,smoothstep(1.,11.,d)); k=mix(k,deep,smoothstep(9.,46.,d));
        float w=d+.7*sin(p.x*.32+t*.7)+.6*sin(p.y*.37-t*.5); k=mix(k,vec3(1.),.85*(1.-smoothstep(1.4,2.1,w)));
        float f=abs(w-4.6-.7*sin(t*.6)); k=mix(k,vec3(1.),.5*(1.-smoothstep(.12,.42,f)));
        float g=sin(p.x*.21+sin(p.y*.17)*1.6)*sin(p.y*.55+t*.35+sin(p.x*.09)*2.); k+=.07*smoothstep(.90,.97,g)*step(7.,d);
        float z=length(p); k=mix(k,vec3(.70,.90,.95),smoothstep(far*1.7,far*5.5,z)); gl_FragColor=vec4(k,1.);
#include <colorspace_fragment>
      }` })); sea.material.toneMapped = false; sea.position.y = 0.12; scene.add(sea);
  scene.background = new THREE.Color().setRGB(.70, .90, .95, THREE.LinearSRGBColorSpace);
  // солнце и тени
  scene.add(new THREE.HemisphereLight('#eaf7ff', '#f3dfb4', 2.35)); sun = new THREE.DirectionalLight('#fff0cf', 2.3);
  sun.position.set(far * 0.75, far * 1.35, far * 0.85); sun.castShadow = true; const sc = sun.shadow.camera; sc.left = sc.bottom = -far * 1.05; sc.right = sc.top = far * 1.05; sc.near = 1; sc.far = far * 4;
  sun.shadow.mapSize.setScalar(Math.min(4096, renderer.capabilities.maxTextureSize)); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.12; scene.add(sun);
  world.far = far;
}
const world = { far: 100 };

const portrait = () => innerWidth < 900;
function region() { // свободная от панелей часть экрана, px
  if (document.body.classList.contains('film')) return [0, innerHeight * 0.3, innerWidth, innerHeight * 0.92];
  if (!portrait()) return [392, 16, innerWidth - 16, innerHeight - 24];
  return [6, $('#top').getBoundingClientRect().bottom + 8, innerWidth - 6, innerHeight - $('#bot').offsetHeight - 22];
}
function fit(pts, el, az) { // подбираем камеру так, чтобы точки влезли в свободную часть экрана
  const c = camera.clone(), [l, t, r, b] = region(), W = innerWidth, Hh = innerHeight, tg = new THREE.Vector3(); let dist = world.far * 8;
  for (const p of pts) tg.add(p); tg.divideScalar(pts.length); const p2 = new THREE.Vector3();
  for (let i = 0; i < 14; i++) {
    const v = look(tg.x, tg.y, tg.z, dist, el, az); c.position.copy(v.p); c.lookAt(v.t); c.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of pts) { p2.copy(q).project(c); const x = (p2.x + 1) / 2 * W, y = (1 - p2.y) / 2 * Hh; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    dist *= Math.max((x1 - x0) / (r - l), (y1 - y0) / (b - t));
    const u = 2 * dist * Math.tan(c.fov * Math.PI / 360) / Hh, dx = ((x0 + x1) / 2 - (l + r) / 2) * u, dy = ((y0 + y1) / 2 - (t + b) / 2) * u / Math.sin(el);
    tg.x += Math.cos(az) * dx + Math.sin(az) * dy; tg.z += -Math.sin(az) * dx + Math.cos(az) * dy;
  }
  return look(tg.x, tg.y, tg.z, dist, el, az);
}
const ringPts = (is, h = 0) => Array.from({ length: 12 }, (_, i) => new THREE.Vector3(is.x + Math.cos(i / 6 * Math.PI) * is.R, h, is.z + Math.sin(i / 6 * Math.PI) * is.R));
const home = () => fit(isles.flatMap((i) => ringPts(i)), portrait() ? 0.95 : 0.78, 0);
function look(x, y, z, dist, el = 0.5, az = 0.22) {
  const t = new THREE.Vector3(x, y, z); return { t, p: new THREE.Vector3(x + Math.sin(az) * Math.cos(el) * dist, y + Math.sin(el) * dist, z + Math.cos(az) * Math.cos(el) * dist) };
}
let fly = function (v, ms = 1500) {
  if (calm || !ms) { camera.position.copy(v.p); controls.target.copy(v.t); controls.update(); tween = null; return; }
  tween = { a: performance.now(), ms, p0: camera.position.clone(), t0: controls.target.clone(), ...v };
};
const viewIsle = (is) => fit([...ringPts(is), new THREE.Vector3(is.x, 15, is.z - is.core * 0.6)], 0.56, 0.24);
const viewFlat = (is, n) => { const h = is.houses[Math.floor((n - 1) / PER)], f = M.flatPos((n - 1) % PER), up = portrait(); return up ? look(h.x + f.x * 0.45, GY + 1.5, h.z + 3, 70, 0.24, 0.34) : look(h.x + f.x * 0.4 - 5, GY + 5.4, h.z + 3, 46 * Math.max(1, 1.75 * innerHeight / innerWidth), 0.2, 0.36); };

function initScene() {
  renderer = new THREE.WebGLRenderer({ canvas: $('#c'), antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(32, 1, 1, 5000);
  build();
  controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true; controls.dampingFactor = 0.08; controls.maxPolarAngle = 1.42; controls.minDistance = 14; controls.maxDistance = world.far * 9; controls.screenSpacePanning = false; controls.zoomSpeed = 1.1;
  controls.touches = { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_ROTATE }; controls.mouseButtons = { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE };
  controls.addEventListener('start', () => { tween = null; });
  controls.addEventListener('change', () => { const t = controls.target, m = world.far * 1.1, x = THREE.MathUtils.clamp(t.x, -m, m), z = THREE.MathUtils.clamp(t.z, -m, m); if (x !== t.x || z !== t.z) { camera.position.x += x - t.x; camera.position.z += z - t.z; t.x = x; t.z = z; } });
  addEventListener('resize', resize); resize();
  let dn = null; const el = renderer.domElement;
  el.addEventListener('pointerdown', (e) => { dn = [e.clientX, e.clientY, Date.now()]; });
  el.addEventListener('pointerup', (e) => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 7 || Date.now() - dn[2] > 500) return; tap(e.clientX, e.clientY); });
}
function start() { const h = home(); controls.target.copy(h.t); camera.position.copy(h.p); if (!calm && !location.hash) { camera.position.sub(h.t).multiplyScalar(1.35).add(h.t); fly(h, 1800); } controls.update(); }
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
const ray = new THREE.Raycaster();
function tap(x, y) {
  ray.setFromCamera({ x: x / innerWidth * 2 - 1, y: 1 - y / innerHeight * 2 }, camera);
  const k = matchMedia('(pointer:coarse)').matches ? 26 : 18; let best = null, bd = k;
  for (const q of people.list) { if (camera.position.distanceTo(q.p) > 260) continue; V.copy(q.p); V.y -= 1.5; V.project(camera); if (V.z > 1) continue; const d = Math.hypot((V.x + 1) / 2 * innerWidth - x, (1 - V.y) / 2 * innerHeight - y); if (d < bd) { bd = d; best = q; } }
  if (best) return openPerson(best);
  winMesh.computeBoundingSphere(); const hit = ray.intersectObject(winMesh)[0];
  if (hit) { const { is, n } = pick[hit.instanceId]; return openFlat(is, n); }
  closeCard();
  const p = ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -1), new THREE.Vector3()); if (!p) return;
  const is = isles.find((i) => Math.hypot(p.x - i.x, p.z - i.z) < i.R); if (is && camera.position.distanceTo(controls.target) > is.R * 6) fly(viewIsle(is));
}

/* ---- подписи поверх сцены ---- */
const labels = [];
function makeLabels() {
  const box = $('#labels'); const mk = (cls, html, x, y, z, far, near = 0) => { const e = document.createElement('div'); e.className = 'lb ' + cls; e.innerHTML = html; box.append(e); labels.push({ e, v: new THREE.Vector3(x, y, z), far, near }); return e; };
  for (const q of people.list) { const r = (q.is.d.nicks || {})[q.n]; if (r) { mk('nick', '@' + esc(r.nick), 0, 0, 0, 240); const l = labels[labels.length - 1]; l.v = q.p; l.w8 = q; } }
  for (const is of isles) {
    const e = mk('isle', `<b>${esc(is.d.name)}</b><span>${fmt(is.d.subs)}</span>`, is.x, 0.5, is.z + is.R + 2.5, 1e6, is.R * 2.2); e.style.setProperty('--k', COLORS[is.d.id]);
    is.houses.forEach((h) => mk('house', `Дом ${h.no}<i>${h.used} из ${PER}</i>`, h.x, GY + M.H.top + 3.6, h.z, 175));
    mk('site', `Дом ${is.built + 1} строим`, is.site.x, GY + 9, is.site.z, 175);
    for (const [n, r] of Object.entries(is.d.nicks || {})) { if (+n > is.d.subs) continue; const h = is.houses[Math.floor((n - 1) / PER)], f = M.flatPos((n - 1) % PER); mk('nick', '@' + esc(r.nick), h.x + f.x, GY + f.y - 1.05, h.z + M.H.d / 2 + 1, 95); }
  }
}
let sel; // отметка выбранной квартиры
function mark(is, n, w) {
  if (!sel) { const e = document.createElement('div'); e.className = 'lb sel'; $('#labels').append(e); sel = { e, v: new THREE.Vector3(), far: 1e6, near: 0 }; labels.unshift(sel); }
  if (!is) { sel.far = 0; return; }
  const h = is.houses[Math.floor((n - 1) / PER)], f = M.flatPos((n - 1) % PER), r = (is.d.nicks || {})[n]; sel.far = 1e6; sel.w = undefined; if (w) sel.v = w.p; else sel.v = new THREE.Vector3(h.x + f.x, GY + f.y + 1.5, h.z + M.H.d / 2 + 0.9); sel.e.textContent = r && n <= is.d.subs ? '@' + r.nick : w ? `Житель №${n}` : `Квартира ${n}`;
}
function drawLabels() {
  const w = innerWidth, h = innerHeight; let shown = 0;
  const taken = [];
  for (const l of labels) {
    const dist = camera.position.distanceTo(l.v); V.copy(l.v).project(camera);
    let ok = V.z < 1 && dist < l.far && dist > l.near && Math.abs(V.x) < 1.05 && Math.abs(V.y) < 1.05 && shown < 60 && !(l.w8 && cur && cur.w === l.w8);
    const x = (V.x + 1) / 2 * w, y = (1 - V.y) / 2 * h;
    if (ok && !l.e.classList.contains('isle')) { l.w ??= l.e.offsetWidth || 70; for (const q of taken) if (Math.abs(q[0] - x) < (q[2] + l.w) / 2 && Math.abs(q[1] - y) < 26) { ok = false; break; } }
    if (ok) { taken.push([x, y, l.w || 100]); shown++; l.e.style.transform = `translate(-50%,-50%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; }
    if (l.on !== ok) { l.on = ok; l.e.style.visibility = ok ? 'visible' : 'hidden'; }
  }
}
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
let last = 0, first = true;
function step(now) {
  const t = now / 1000, dt = Math.min(0.1, t - last); last = t;
  if (tween) { const k = Math.min(1, (now - tween.a) / tween.ms), e = ease(k); camera.position.lerpVectors(tween.p0, tween.p, e); controls.target.lerpVectors(tween.t0, tween.t, e); if (k === 1) tween = null; }
  controls.update();
  if (!calm || first) {
    sea.material.uniforms.t.value = t;
    people.list.forEach((q, i) => { const stop = cur && cur.w === q; if (!stop) q.a += q.v * dt / q.r; const x = q.is.x + Math.cos(q.a) * q.r, z = q.is.z + Math.sin(q.a) * q.r, y = GY + Math.abs(Math.sin(t * 5 + q.o)) * (stop ? 0.5 : 0.16); q.p.set(x, y + 2.5, z); const m = mat(x, y, z, -q.a, stop ? 1.35 : 1); people.b.setMatrixAt(i, m); people.h.setMatrixAt(i, m); });
    people.b.instanceMatrix.needsUpdate = people.h.instanceMatrix.needsUpdate = true;
    for (const b of boats) { b.a += b.v * dt / b.r * 2.2; b.m.position.set(Math.cos(b.a) * b.r, 0.05 + Math.sin(t * 1.4 + b.r) * 0.12, Math.sin(b.a) * b.r); b.m.rotation.set(0, -b.a - Math.PI / 2 * Math.sign(b.v), Math.sin(t + b.r) * 0.03); }
  }
  renderer.render(scene, camera); if (first) { first = false; renderer.shadowMap.autoUpdate = false; }
  drawLabels();
}
let running = true;
function loop(now) { if (!running) return; step(now); requestAnimationFrame(loop); }

/* ================= ИНТЕРФЕЙС ================= */
const total = () => state.districts.reduce((s, d) => s + d.subs, 0);
function drawUI() {
  const n = total(), goal = [100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000, 1e6].find((g) => g > n) || n;
  $('#sum').innerHTML = `<b>${fmt(n)}</b> ${plural(n, 'житель', 'жителя', 'жителей')}, день ${today()}`;
  $('#goal i').style.width = Math.max(2, n / goal * 100) + '%'; $('#goalt').textContent = `До ${fmt(goal)} жителей осталось ${fmt(goal - n)}`;
  const order = [...isles].sort((a, b) => b.d.subs - a.d.subs);
  document.body.classList.toggle('big', n >= 1000);
  $('#dist').innerHTML = order.map((is) => { const d = is.d, up = d.subs - d.prev, free = is.built * PER - d.subs;
    const note = !d.url ? 'скоро открытие' : free ? `${free} ${plural(free, 'квартира свободна', 'квартиры свободны', 'квартир свободно')}` : `строим дом ${is.built + 1}`;
    return `<button data-id="${d.id}" style="--k:${COLORS[d.id]}"><span class="nm">${esc(d.name)}</span><span class="ct">${fmt(d.subs)}${up > 0 ? `<em>+${fmt(up)}</em>` : ''}</span><span class="nt">${esc(d.net)}: ${note}</span></button>`; }).join('');
  $('#dist').onclick = (e) => { const b = e.target.closest('button'); if (b) { closeCard(); fly(viewIsle(byId[b.dataset.id])); } };
  $('#nets').innerHTML = isles.map((is) => is.d.url ? `<a href="${esc(is.d.url)}" target="_blank" rel="noopener" style="--k:${COLORS[is.d.id]}"><b>${esc(is.d.net)}</b><span>квартира ${is.d.subs + 1} в районе ${esc(is.d.name)}</span></a>` : '').join('');
}
let cur;
const addr = (is, n) => ({ house: Math.floor((n - 1) / PER) + 1, floor: Math.floor(((n - 1) % PER) / 4) + 1 });
const dmy = (s) => s.split('-').reverse().join('.');
function openPerson(w) {
  openFlat(w.is, w.n, false, w); const dx = w.p.x - w.is.x, dz = w.p.z - w.is.z, up = portrait();
  const az = Math.atan2(dx, dz), sh = up ? 0 : 4;
  fly(look(w.p.x - Math.cos(az) * sh, up ? -1.5 : 2, w.p.z + Math.sin(az) * sh, up ? 46 : 32, 0.42, Math.atan2(dx, dz)), 1100);
}
function openFlat(is, n, move = true, w = null) {
  cur = { is, n, w }; const r = (is.d.nicks || {})[n], live = n <= is.d.subs, a = addr(is, n), el = $('#card');
  el.className = 'pan ' + (live ? 'live' : 'free');
  $('#cd').innerHTML = `<p class="hd">${live ? `Прописка №${n}` : 'Свободная квартира'}</p>
    <h2${r && r.nick.length > 12 ? ' class="lg"' : ''}>${live ? (r ? '@' + esc(r.nick) : `Житель №${n}`) : `Квартира ${n}`}</h2>
    <p>${esc(is.d.name)}, дом ${a.house}, квартира ${n}, этаж ${a.floor}</p>
    ${r ? `<p class="dt">Дата заселения: ${dmy(r.date)}</p>` : `<p class="dt">${live ? 'Ник пока не вписан. Если это ты, напиши комментарий под последним роликом.' : n === is.d.subs + 1 ? 'Следующий подписчик въедет сюда.' : `До тебя в очереди ${n - is.d.subs - 1}.`}</p>`}
    ${live ? `<div class="stamp"><b>Прописан</b><span>дом ${a.house}</span></div>` : ''}`;
  $('#cb').innerHTML = live ? `<button class="main" id="sv">Картинка для сторис</button>${w ? '<button class="sec" id="hm">Показать квартиру</button>' : ''}` : is.d.url ? `<a class="main" href="${esc(is.d.url)}" target="_blank" rel="noopener">Подписаться и въехать</a>` : '';
  if (live) $('#sv').onclick = story; if (w) $('#hm').onclick = () => openFlat(is, n);
  document.body.classList.add('carded'); mark(is, n, w); if (move) fly(viewFlat(is, n)); history.replaceState(0, '', `#${is.d.id}-${n}`);
}
function closeCard() { if (!document.body.classList.contains('carded')) return; document.body.classList.remove('carded'); mark(); cur = null; history.replaceState(0, '', location.pathname + location.search); }

function find(q) {
  q = q.trim().replace(/^@/, '').toLowerCase(); if (!q) return null; const out = [];
  for (const is of isles) { for (const [n, r] of Object.entries(is.d.nicks || {})) if (+n <= is.d.subs && r.nick.toLowerCase().includes(q)) out.push({ is, n: +n, r }); }
  if (/^\d+$/.test(q)) for (const is of isles) if (+q >= 1 && +q <= is.d.subs && !out.some((o) => o.is === is && o.n === +q)) out.push({ is, n: +q, r: (is.d.nicks || {})[q] });
  return out.slice(0, 6);
}
function initSearch() {
  const i = $('#q'), box = $('#res'); let r = [];
  const show = () => { r = find(i.value); if (!r) { box.hidden = true; return; } box.hidden = false;
    box.innerHTML = r.length ? r.map((o, k) => `<button type="button" data-k="${k}"><b>${o.r ? '@' + esc(o.r.nick) : 'Житель №' + o.n}</b><span>${esc(o.is.d.name)}, дом ${addr(o.is, o.n).house}, кв. ${o.n}</span></button>`).join('') : '<p>Такого ника пока нет. Подпишись, напиши комментарий под последним роликом, и он появится здесь.</p>'; };
  i.oninput = show; i.onfocus = show;
  const go = (o) => { box.hidden = true; i.blur(); openFlat(o.is, o.n); };
  box.onclick = (e) => { const b = e.target.closest('button'); if (b) go(r[b.dataset.k]); };
  $('#sf').onsubmit = (e) => { e.preventDefault(); show(); if (r && r.length) go(r[0]); };
  document.addEventListener('pointerdown', (e) => { if (!e.target.closest('#sf')) box.hidden = true; });
}

/* ---- картинка для сторис 1080×1920 ---- */
async function story() {
  const { is, n } = cur, r = (is.d.nicks || {})[n], a = addr(is, n), btn = $('#sv'); btn.disabled = true;
  await document.fonts.ready;
  const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; const x = c.getContext('2d');
  running = false; const p0 = camera.position.clone(), t0 = controls.target.clone(), pr = renderer.getPixelRatio();
  const h = is.houses[a.house - 1], v = look(h.x, GY + 3.4, h.z, 62, 0.3, 0.34); renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false); camera.aspect = 1080 / 1920; camera.position.copy(v.p); camera.lookAt(v.t); camera.updateProjectionMatrix();
  renderer.render(scene, camera); x.drawImage(renderer.domElement, 0, 0, 1080, 1920);
  const fp = M.flatPos((n - 1) % PER), w3 = new THREE.Vector3(h.x + fp.x, GY + fp.y + 0.9, h.z + M.H.d / 2 + 0.3).project(camera), px = (w3.x + 1) * 540, py = (1 - w3.y) * 960;
  renderer.setPixelRatio(pr); resize(); camera.position.copy(p0); controls.target.copy(t0); running = true; requestAnimationFrame(loop);
  const F = (w, s) => { x.font = `${w} ${s}px Golos, sans-serif`; };
  x.textAlign = 'center'; x.lineJoin = 'round'; x.strokeStyle = '#0b4a82'; x.fillStyle = '#fff'; x.lineWidth = 22; F(900, 104);
  for (const [s, y] of [['Я прописан', 300], ['в Пхукетской области', 408]]) { F(900, s.length > 14 ? 88 : 104); x.strokeText(s, 540, y); x.fillText(s, 540, y); }
  F(900, 38); const tx = 'Я тут', tw = x.measureText(tx).width + 44; x.fillStyle = '#ffc21a'; x.beginPath(); x.roundRect(px - tw / 2, py - 86, tw, 64, 12); x.fill(); x.beginPath(); x.moveTo(px - 16, py - 24); x.lineTo(px + 16, py - 24); x.lineTo(px, py - 2); x.fill(); x.fillStyle = '#132a3e'; x.fillText(tx, px, py - 40);
  const X = 70, Y = 1270, W = 940, Hh = 330; x.shadowColor = 'rgba(5,40,75,.35)'; x.shadowBlur = 40; x.shadowOffsetY = 14; x.fillStyle = '#fffaf0'; x.beginPath(); x.roundRect(X, Y, W, Hh, 26); x.fill(); x.shadowColor = 'transparent';
  x.strokeStyle = '#ffc21a'; x.lineWidth = 8; x.stroke(); x.textAlign = 'left'; x.fillStyle = '#0b4a82'; F(700, 34); x.fillText(`Пхукетская область. Прописка №${n}`, X + 46, Y + 72);
  const nm = r ? '@' + r.nick : `Житель №${n}`; let s = 76; do { F(900, s); s -= 2; } while (x.measureText(nm).width > 610); x.fillStyle = '#132a3e'; x.fillText(nm, X + 46, Y + 164);
  F(600, 36); x.fillText(`${is.d.name}, дом ${a.house}`, X + 46, Y + 226); F(500, 32); x.fillStyle = '#5b6b78'; x.fillText(`Квартира ${n}, этаж ${a.floor}`, X + 46, Y + 276);
  x.save(); x.translate(X + W - 145, Y + 205); x.rotate(-0.24); x.strokeStyle = x.fillStyle = '#d8392f'; x.lineWidth = 7; x.beginPath(); x.arc(0, 0, 96, 0, 7); x.stroke(); x.lineWidth = 3; x.beginPath(); x.arc(0, 0, 84, 0, 7); x.stroke(); x.textAlign = 'center'; F(900, 30); x.fillText('Прописан', 0, 2); F(700, 24); x.fillText('дом ' + a.house, 0, 36); x.restore();
  x.textAlign = 'center'; x.fillStyle = '#fff'; x.strokeStyle = '#0b4a82'; x.lineWidth = 12; F(700, 40); const u = location.host + location.pathname.replace(/\/(index\.html)?$/, ''); x.strokeText(u, 540, 1690); x.fillText(u, 540, 1690);
  const blob = await new Promise((k) => c.toBlob(k, 'image/png')), file = new File([blob], `propiska-${is.d.id}-${n}.png`, { type: 'image/png' }); window.__story = c;
  btn.disabled = false;
  if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return; } catch (e) { if (e.name === 'AbortError') return; } }
  const l = document.createElement('a'); l.href = URL.createObjectURL(blob); l.download = file.name; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 5e3); btn.textContent = 'Картинка сохранена'; setTimeout(() => { btn.textContent = 'Картинка для сторис'; }, 2500);
}

/* ---- режим съёмки: адрес сайта + #film ---- */
function film() {
  document.body.classList.add('film'); $('#film').innerHTML = `<b>День ${today()}</b><strong>${fmt(total())} ${plural(total(), 'житель', 'жителя', 'жителей')}</strong><span></span>`;
  const seq = [null, ...[...isles].filter((i) => i.d.subs).sort((a, b) => a.d.subs - b.d.subs)]; let i = 0; const cap = $('#film span');
  const next = () => { const is = seq[i++ % seq.length]; cap.textContent = is ? `${is.d.name}: ${fmt(is.d.subs)}${is.d.subs > is.d.prev ? ` (+${is.d.subs - is.d.prev})` : ''}` : 'Подписка = прописка'; fly(is ? viewIsle(is) : home(), 2600); }; next(); setInterval(next, 5200);
}

async function main() {
  try { state = await load(); } catch { $('#load').innerHTML = 'Не удалось загрузить жителей. Проверь интернет и обнови страницу.'; return; }
  const f = Promise.all(['900 40px Golos', '600 40px Golos'].map((s) => document.fonts.load(s, 'Пхукетская @1'))).catch(() => 0); await Promise.race([f, new Promise((r) => setTimeout(r, 2500))]);
  try { initScene(); makeLabels(); } catch (e) { console.error(e); isles = state.districts.map((d, k) => plan(d, k)); byId = Object.fromEntries(isles.map((i) => [i.d.id, i])); drawUI(); fly = () => 0; $('#load').innerHTML = 'Телефон не показывает 3D. Попробуй открыть сайт в Chrome или Safari.'; return; }
  drawUI(); start(); initSearch(); $('#load').remove();
  const how = $('#how'); $('#join').onclick = () => how.showModal(); $('#hx').onclick = () => how.close(); how.onclick = (e) => { if (e.target === how) how.close(); };
  $('#cx').onclick = () => { const is = cur?.is; closeCard(); if (is) fly(viewIsle(is)); }; $('#home').onclick = () => { closeCard(); fly(home()); };
  addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCard(); });
  requestAnimationFrame(loop);
  const m = location.hash.match(/^#([a-z]+)-(\d+)$/); if (FILM) film(); else if (m && byId[m[1]] && +m[2] >= 1 && +m[2] <= byId[m[1]].built * PER) openFlat(byId[m[1]], +m[2]);
  window.__ob = { people, openPerson, tap, isles, camera, controls, stop() { running = false; }, step, fly, viewIsle, viewFlat, home, openFlat };
}
main();
