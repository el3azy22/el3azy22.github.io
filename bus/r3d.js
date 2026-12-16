// «باص الفريق» — العرض الثلاثي الأبعاد (three.js).
// محرك اللعب نفسه ما يتغير: الفيزياء والمسارات والنقاط وتحقق السيرفر كلها في index.html.
// هالملف يقرا حالة اللعبة (segments، position، playerX، cars…) ويرسمها كعالم ثلاثي الأبعاد حقيقي،
// والسما والجبال والمعالم البعيدة ترتسم ورا العالم من نفس رسومات اللعبة.
import * as THREE from 'three';
import {GLTFLoader} from './lib/loaders/GLTFLoader.js';

const M = 1/250;               // وحدة اللعبة ← متر (حارة 933 وحدة ≈ 3.7 م)
const KC = 0.0011;             // انحناء اللعبة ← زاوية حقيقية لكل شريحة
const VIEW = 700;              // كم شريحة قدّام ننشط فيها الأشياء
const R3D = window.R3D = {on: false, ready: false, failed: false};
const G = new Proxy({}, {get: (_, k) => window.G3 ? window.G3[k] : undefined});

let renderer, scene, camera, glc, bgc, bg, hemi, sun, fog;
let built = null, P = null, TH = null, roadMesh = null, groundMesh = null, discMesh = null, tunnels = null;
let busObj = null, busMats = [], brakeMat = null, stadMesh = null, stadKey = '', glowSpr = null;
const models = {};
const texCache = new Map();
const pool = []; let poolN = 0;
let camPos = new THREE.Vector3(), camLook = new THREE.Vector3(), camInit = false, camYaw = 0;

function make() {
  glc = document.createElement('canvas'); glc.id = 'g3d';
  bgc = document.createElement('canvas'); bgc.id = 'g3bg';
  const g = document.getElementById('game');
  for (const c of [bgc, glc]) { c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;display:block;pointer-events:none'; g.parentNode.insertBefore(c, g); }
  bgc.style.zIndex = 0; glc.style.zIndex = 0; g.style.position = 'fixed'; g.style.background = 'transparent';
  bg = bgc.getContext('2d');
  renderer = new THREE.WebGLRenderer({canvas: glc, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: true});
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.5;
  scene = new THREE.Scene();
  fog = new THREE.Fog(0x4a3a55, 160, 1300); scene.fog = fog;
  camera = new THREE.PerspectiveCamera(62, 1, 0.3, 3000);
  hemi = new THREE.HemisphereLight(0xb7acd8, 0x4a3a30, 1.6); scene.add(hemi);
  sun = new THREE.DirectionalLight(0xffb27a, 1.9); sun.position.set(-120, 60, 80); scene.add(sun); scene.add(sun.target);
  const ambL = new THREE.AmbientLight(0x6a5f8a, 0.9); scene.add(ambL);
  // لمعة الملعب في السما
  const gc = document.createElement('canvas'); gc.width = gc.height = 128; const gg = gc.getContext('2d');
  const gr = gg.createRadialGradient(64, 64, 2, 64, 64, 64); gr.addColorStop(0, 'rgba(255,240,210,.9)'); gr.addColorStop(.3, 'rgba(255,220,160,.35)'); gr.addColorStop(1, 'rgba(255,200,140,0)'); gg.fillStyle = gr; gg.fillRect(0, 0, 128, 128);
  glowSpr = new THREE.SpriteMaterial({map: new THREE.CanvasTexture(gc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false});
  resize3(); addEventListener('resize', resize3);
}
function resize3() {
  if (!renderer) return;
  const dpr = Math.min(window.devicePixelRatio || 1, (window.DPR3 || 2));
  renderer.setPixelRatio(dpr); renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth / innerHeight < .7 ? 66 : 55; camera.updateProjectionMatrix();
  bgc.width = Math.round(innerWidth * Math.min(2, window.devicePixelRatio || 1)); bgc.height = Math.round(innerHeight * Math.min(2, window.devicePixelRatio || 1));
}

// ===== نماذج =====
const loader = new GLTFLoader();
function load(name) { return new Promise(ok => loader.load('m3d/' + name + '.glb', g => ok(g.scene), undefined, () => ok(null))); }
async function loadModels() {
  const [coach, palm, lamp, patrol, suv, pickup] = await Promise.all(['coach', 'palm', 'lamp', 'patrol', 'suv', 'pickup'].map(load));
  Object.assign(models, {coach, palm, lamp: modernLamp(), patrol, suv, pickup});
  if (coach) setupBus(coach);
}
const liveryTex = {};
function liveryFor(file) {
  if (liveryTex[file]) return liveryTex[file];
  const t = new THREE.TextureLoader().load('m3d/livery/' + file + '.webp'); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.anisotropy = 4;
  return liveryTex[file] = t;
}
function setupBus(root) {
  busObj = new THREE.Group(); const inner = root; inner.rotation.y = Math.PI; busObj.add(inner); scene.add(busObj);
  inner.traverse(o => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach((m, i) => {
      const n = m.name || '';
      if (n === 'bodi3' || n === 'putih') {
        const nm = new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: .25, metalness: 0, clearcoat: .7, clearcoatRoughness: .08});
        nm.userData.u = {map: {value: null}, c1: {value: new THREE.Color('#888')}};
        nm.onBeforeCompile = sh => {
          sh.uniforms.livMap = nm.userData.u.map; sh.uniforms.livC1 = nm.userData.u.c1;
          sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP;varying vec3 vON;')
            .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;vON=normal;');
          sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP;varying vec3 vON;uniform sampler2D livMap;uniform vec3 livC1;')
            .replace('#include <color_fragment>', `#include <color_fragment>
              vec3 side = vOP.y < 0.75 ? vec3(0.012) : livC1;
              float rear = smoothstep(0.55, 0.8, -vON.z);
              vec2 uv = vec2(-vOP.x/2.88+0.5, vOP.y/3.55);
              vec3 dec = texture2D(livMap, clamp(uv,0.001,0.999)).rgb;
              vec3 col = mix(side, dec, rear);
              col = mix(col, vec3(0.53), smoothstep(0.6, 0.85, vON.y));
              diffuseColor.rgb = col;`);
        };
        busMats.push(nm);
        if (Array.isArray(o.material)) o.material[i] = nm; else o.material = nm;
      } else if (n === 'kaca') { m.color = new THREE.Color(0x05070a); m.roughness = .05; m.metalness = .3; }
      else if (n === 'Lamp.001') { m.emissive = new THREE.Color(0xff1a10); m.emissiveIntensity = 1.4; brakeMat = m; }
      else if (n === 'hitam' || n === 'hitam_abu') { m.color = new THREE.Color(0x060606); m.roughness = .4; }
    });
  });
  // ظل ناعم تحت الباص
  const sc = document.createElement('canvas'); sc.width = sc.height = 64; const sg = sc.getContext('2d'); const r = sg.createRadialGradient(32, 32, 4, 32, 32, 32); r.addColorStop(0, 'rgba(0,0,0,.6)'); r.addColorStop(1, 'rgba(0,0,0,0)'); sg.fillStyle = r; sg.fillRect(0, 0, 64, 64);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 13.5), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false}));
  sh.rotation.x = -Math.PI / 2; sh.position.y = .03; busObj.add(sh);
}
// عمود إنارة حديث مثل شوارع الإمارات: عمود رمادي، ذراع فوق الشارع، كشاف LED، وعلم الإمارات على العمود
function modernLamp() {
  const g = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({color: 0x9aa0a8, metalness: .7, roughness: .35});
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.09, .16, 10.5, 10).translate(0, 5.25, 0), metal); g.add(pole);
  const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 10.3, 0), new THREE.Vector3(0, 11.2, 0), new THREE.Vector3(3.4, 11.0, 0));
  g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 12, .07, 6), metal));
  const head = new THREE.Mesh(new THREE.BoxGeometry(1.1, .16, .42).translate(3.55, 10.95, 0), metal); g.add(head);
  const led = new THREE.Mesh(new THREE.BoxGeometry(.95, .03, .32).translate(3.55, 10.86, 0), new THREE.MeshBasicMaterial({color: 0xfff1d6})); g.add(led);
  const fc = document.createElement('canvas'); fc.width = 96; fc.height = 48; const f = fc.getContext('2d');
  f.fillStyle = '#00843D'; f.fillRect(24, 0, 72, 16); f.fillStyle = '#fff'; f.fillRect(24, 16, 72, 16); f.fillStyle = '#111'; f.fillRect(24, 32, 72, 16); f.fillStyle = '#C8102E'; f.fillRect(0, 0, 24, 48);
  const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace;
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .5).translate(.55, 7.6, 0), new THREE.MeshStandardMaterial({map: ft, side: THREE.DoubleSide, roughness: .9})); g.add(flag);
  // بقعة الضو على الشارع
  const lc = document.createElement('canvas'); lc.width = lc.height = 64; const l = lc.getContext('2d'); const r = l.createRadialGradient(32, 32, 2, 32, 32, 32); r.addColorStop(0, 'rgba(255,214,150,.55)'); r.addColorStop(1, 'rgba(255,214,150,0)'); l.fillStyle = r; l.fillRect(0, 0, 64, 64);
  const pool2 = new THREE.Mesh(new THREE.PlaneGeometry(9, 9).rotateX(-Math.PI / 2).translate(3.6, .04, 0), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(lc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}));
  g.add(pool2);
  return g;
}
let busClub = '';
function paintBus() {
  if (!busMats.length || typeof G.club==='undefined' || !G.club) return;
  const f = G.club.file || '';
  if (f === busClub) return; busClub = f;
  for (const m of busMats) { m.userData.u.map.value = liveryFor(f); m.userData.u.c1.value.set(G.club.c1 || '#888'); }
}

// ===== صور اللعبة كلوحات =====
function texOf(c) {
  let e = texCache.get(c);
  const v = c._v || 0;
  if (e && e.v === v) return e;
  if (e) { e.tex.needsUpdate = true; e.v = v; return e; }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const mat = new THREE.MeshBasicMaterial({map: tex, transparent: true, alphaTest: .32, depthWrite: true, side: THREE.DoubleSide, fog: true});
  e = {tex, mat, v}; texCache.set(c, e); return e;
}
const planeGeo = new THREE.PlaneGeometry(1, 1).translate(0, .5, 0);
function bill(img, x, y, z, w, ox, yaw, lift) {
  if (!img || !img.width) return;
  let m = pool[poolN];
  if (!m) { m = new THREE.Mesh(planeGeo, null); m.matrixAutoUpdate = true; pool.push(m); scene.add(m); }
  poolN++;
  const e = texOf(img); m.material = e.mat; m.visible = true;
  const lw = img.lw || img.width, lh = img.lh || img.height, h = w * lh / lw;
  m.scale.set(w, h, 1); m.rotation.set(0, yaw, 0);
  const sx = (ox + .5) * w;
  m.position.set(x + Math.cos(yaw) * sx, y + (lift || 0), z - Math.sin(yaw) * sx);
}

// ===== بناء الطريق =====
function roadTex(lanes) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#4a4d55'; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 9000; i++) { const v = Math.random(); g.fillStyle = v < .5 ? `rgba(0,0,0,${.08 + Math.random() * .12})` : `rgba(220,220,225,${.04 + Math.random() * .07})`; g.fillRect(Math.random() * 256, Math.random() * 512, 1.3, 1.3); }
  for (let i = 0; i < 10; i++) { g.fillStyle = 'rgba(0,0,0,.05)'; g.fillRect(256 * (.18 + .64 * Math.random()), 0, 10 + 20 * Math.random(), 512); }
  g.fillStyle = 'rgba(240,240,240,.92)';
  for (let k = 1; k < lanes; k++) { const x = 256 * k / lanes; g.fillRect(x - 3, 0, 6, 220); }
  g.fillStyle = '#f2c84b'; g.fillRect(6, 0, 5, 512); g.fillStyle = 'rgba(240,240,240,.95)'; g.fillRect(245, 0, 5, 512);
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.ClampToEdgeWrapping; t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
function groundTex() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${.04 + Math.random() * .06})`; g.beginPath(); g.ellipse(Math.random() * 256, Math.random() * 256, 10 + Math.random() * 40, 5 + Math.random() * 20, Math.random() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 6000; i++) { g.fillStyle = Math.random() < .5 ? `rgba(0,0,0,${.06 + Math.random() * .1})` : `rgba(255,255,255,${.05 + Math.random() * .1})`; g.fillRect(Math.random() * 256, Math.random() * 256, 1, 1.6); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function zoneCol(s) { const z = (G.ZC[s.zone]) || null; return new THREE.Color(z ? z.l.grass : '#3b4a2a'); }
function build() {
  const N = G.segments.length; if (!N) return;
  P = new Float32Array((N + 1) * 3); TH = new Float32Array(N + 1);
  let x = 0, z = 0, th = 0;
  for (let i = 0; i <= N; i++) {
    const s = G.segments[Math.min(i, N - 1)];
    const y = (i < N ? s.p1.world.y : s.p2.world.y) * M;
    P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z; TH[i] = th;
    if (i < N) { th += s.curve * KC; x += Math.sin(th) * G.SEG * M; z -= Math.cos(th) * G.SEG * M; }
  }
  const hw = G.ROADW * M, rw = hw * .09;
  // الطريق + الأكتاف + الأرض كشريط واحد لكل نوع
  const mk = (left, right, uvU, perV, colorFn) => {
    const pos = new Float32Array((N + 1) * 2 * 3), uv = new Float32Array((N + 1) * 2 * 2), col = colorFn ? new Float32Array((N + 1) * 2 * 3) : null, idx = [];
    let dist = 0;
    for (let i = 0; i <= N; i++) {
      const cx = P[i * 3], cy = P[i * 3 + 1], cz = P[i * 3 + 2], t = TH[i], rx = Math.cos(t), rz = Math.sin(t);
      pos.set([cx + rx * left, cy, cz + rz * left, cx + rx * right, cy, cz + rz * right], i * 6);
      if (i > 0) dist += G.SEG * M;
      uv.set([uvU[0], dist / perV, uvU[1], dist / perV], i * 4);
      if (col) { const c = colorFn(i); col.set([c.r, c.g, c.b, c.r, c.g, c.b], i * 6); }
      if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    if (col) geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    geo.setIndex(idx); geo.computeVertexNormals(); return geo;
  };
  for (const m of [roadMesh, groundMesh, discMesh]) if (m) { scene.remove(m); m.geometry.dispose(); }
  if (built && built.extra) built.extra.forEach(o => { scene.remove(o); o.geometry && o.geometry.dispose(); });
  const extra = [];
  {const rt = roadTex(G.LANES); roadMesh = new THREE.Mesh(mk(-hw, hw, [0, 1], 24), new THREE.MeshStandardMaterial({map: rt, emissiveMap: rt, roughness: .82, metalness: 0, emissive: 0xffffff, emissiveIntensity: .16}));}
  scene.add(roadMesh);
  // أكتاف الطريق: أحمر وأبيض
  const ru = (a, b) => new THREE.Mesh(mk(a, b, [0, 1], 1e9, i => new THREE.Color(Math.floor(i / G.RUMBLE) % 2 ? '#c8102e' : '#ececec')), new THREE.MeshStandardMaterial({vertexColors: true, roughness: .7}));
  const r1 = ru(-hw - rw, -hw), r2 = ru(hw, hw + rw); r1.position.y = r2.position.y = .01; scene.add(r1, r2); extra.push(r1, r2);
  // الأرض على الجنبين بلون المنطقة
  const gt = groundTex(); gt.repeat.set(30, 1);
  const gm = new THREE.MeshStandardMaterial({vertexColors: true, map: gt, roughness: 1, emissive: 0x2a2620, emissiveIntensity: .5});
  const gL = new THREE.Mesh(mk(-hw - 420, -hw - rw, [0, 12], 8, i => zoneCol(G.segments[Math.min(i, N - 1)])), gm);
  const gR = new THREE.Mesh(mk(hw + rw, hw + 420, [0, 12], 8, i => zoneCol(G.segments[Math.min(i, N - 1)])), gm);
  gL.position.y = gR.position.y = -.02; scene.add(gL, gR); extra.push(gL, gR);
  // أرض بعيدة واسعة تحت كل شي
  discMesh = new THREE.Mesh(new THREE.CircleGeometry(5000, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({color: zoneCol(G.segments[0]), roughness: 1, emissive: 0x2a2620, emissiveIntensity: .5}));
  scene.add(discMesh);
  // الأنفاق
  for (let i = 0; i < N; i++) {
    const s = G.segments[i]; if (s.tunnel === undefined) continue;
    let j = i; while (j < N && G.segments[j].tunnel !== undefined) j++;
    const tg = mk(-hw - 1.5, hw + 1.5, [0, 1], 6); const pos = tg.attributes.position;
    const tm = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({color: 0x3a3a44, side: THREE.DoubleSide, roughness: .8}));
    tm.geometry.setDrawRange(i * 6, (j - i) * 6); tm.position.y = 7.2; scene.add(tm); extra.push(tm);
    const wallL = new THREE.Mesh(mk(-hw - 1.6, -hw - 1.5, [0, 1], 6), new THREE.MeshStandardMaterial({color: 0x9a8e7c, side: THREE.DoubleSide}));
    i = j;
  }
  built = {segs: G.segments, n: N, route: G.routeKey, roadw: G.ROADW, extra};
  stadKey = '';
}

// ===== النخيل والأعمدة كنماذج حقيقية متكررة =====
let inst = {};
function instanced(name, model, max) {
  if (inst[name]) return inst[name];
  if (!model) return null;
  const parts = [];
  model.updateMatrixWorld(true);
  model.traverse(o => { if (o.isMesh) { const im = new THREE.InstancedMesh(o.geometry, o.material, max); im.count = 0; im.frustumCulled = false; im.userData.base = o.matrixWorld.clone(); scene.add(im); parts.push(im); } });
  return inst[name] = {parts, n: 0};
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _p = new THREE.Vector3(), _e = new THREE.Euler();
function placeInst(I, x, y, z, yaw, sc) {
  if (!I) return false;
  _e.set(0, yaw, 0); _q.setFromEuler(_e); _s.set(sc, sc, sc); _p.set(x, y, z); _m.compose(_p, _q, _s);
  for (const im of I.parts) { if (I.n < im.instanceMatrix.count) { const mm = _m.clone().multiply(im.userData.base); im.setMatrixAt(I.n, mm); } }
  I.n++; return true;
}
function instBegin() { for (const k in inst) inst[k].n = 0; }
function instEnd() { for (const k in inst) { const I = inst[k]; for (const im of I.parts) { im.count = Math.min(I.n, im.instanceMatrix.count); im.instanceMatrix.needsUpdate = true; } } }

// ===== موقع أي نقطة على الطريق =====
function at(zUnits, lat) {
  const f = zUnits / G.SEG, i = Math.max(0, Math.min(built.n - 1, Math.floor(f))), t = f - i;
  const a = i * 3, b = (i + 1) * 3;
  const th = TH[i] + (TH[i + 1] - TH[i]) * t;
  const x = P[a] + (P[b] - P[a]) * t, y = P[a + 1] + (P[b + 1] - P[a + 1]) * t, z = P[a + 2] + (P[b + 2] - P[a + 2]) * t;
  const l = (lat || 0) * M;
  return {x: x + Math.cos(th) * l, y, z: z + Math.sin(th) * l, th};
}

// ===== الخلفية: السما والجبال والمعالم من رسومات اللعبة، تدور مع الكاميرا =====
function drawBg(hz, yaw) {
  const w = bgc.width, h = bgc.height, k = w / innerWidth;
  bg.setTransform(1, 0, 0, 1, 0, 0);
  if (typeof G.skyC!=='undefined' && G.skyC && G.skyC.width) { const sh = hz * k + 2; bg.drawImage(G.skyC, 0, 0, G.skyC.width, G.skyC.height, 0, 0, w, sh); bg.fillStyle = (typeof G.curFog!=='undefined'&&G.curFog) || '#3a2e40'; bg.fillRect(0, sh - 1, w, h - sh + 1); }
  else { bg.fillStyle = '#251d4b'; bg.fillRect(0, 0, w, h); }
  const lay = (c, rate) => {
    if (!c || !c.width) return;
    const lw = c.lw || c.width / (G.DPR || 1), lh = c.lh || c.height / (G.DPR || 1);
    const off = -yaw * rate * lw / (Math.PI * 2) * 3, dy = (hz - G.HZ);
    let x = -(((off % lw) + lw) % lw);
    for (; x < innerWidth; x += lw) bg.drawImage(c, x * k, dy * k, lw * k, lh * k);
  };
  lay(G.farC, 1); lay(G.nearC, 1.6);
}

// ===== كل إطار =====
const _v = new THREE.Vector3();
function frame3() {
  if (!built || built.segs !== G.segments || built.n !== G.segments.length || built.roadw !== G.ROADW) build();
  if (!built) return;
  paintBus();
  // الطقس واللون
  const fc = new THREE.Color(G.curFog || '#4a3a55'); fog.color.copy(fc);
  const wx = G.wxAmt || 0; fog.near = 160 * (1 - .75 * wx); fog.far = 1300 * (1 - .78 * wx);
  const sunset = typeof G.ENV!=='undefined' && G.ENV.look === 'sunset';
  hemi.intensity = sunset ? 2.0 : 1.55; sun.intensity = sunset ? 2.6 : 1.4; sun.color.set(sunset ? 0xffa060 : 0xbfa8ff);
  // الباص
  const bz = G.position + G.PLAYERZ, B = at(bz, G.playerX * G.ROADW);
  if (busObj) {
    busObj.position.set(B.x, B.y, B.z);
    busObj.rotation.set(0, -B.th - (G.tilt || 0) * 2.2, (G.tilt || 0) * .8);
    if (brakeMat) brakeMat.emissiveIntensity = G.keys.brake && G.state === 'play' ? 5 : 1.2;
  }
  // الكاميرا: ورا الباص وفوقه، وتلحقه بنعومة
  const back = at(bz - 17 / M, G.playerX * G.ROADW * .85), ahead = at(bz + 40 / M, G.playerX * G.ROADW * .4);
  const tgtPos = new THREE.Vector3(back.x, back.y + 6.4, back.z), tgtLook = new THREE.Vector3(ahead.x, ahead.y + 1.2, ahead.z);
  if (!camInit || G.state === 'menu' || G.state === 'count') { camPos.copy(tgtPos); camLook.copy(tgtLook); camInit = true; }
  else { const now = performance.now(), dt = Math.min(.1, (now - (frame3.t || now)) / 1000); frame3.t = now; camPos.lerp(tgtPos, 1 - Math.exp(-dt * 14)); camLook.lerp(tgtLook, 1 - Math.exp(-dt * 16)); }
  const sh = (G.shake || 0) > 0 && G.state === 'play' ? shake : 0;
  camera.position.set(camPos.x + (Math.random() - .5) * sh * .5, camPos.y + (Math.random() - .5) * sh * .4, camPos.z);
  camera.lookAt(camLook);
  camYaw = Math.atan2(camLook.x - camPos.x, -(camLook.z - camPos.z));
  sun.position.set(camPos.x - 120, camPos.y + 60, camPos.z + 80); sun.target.position.copy(camLook);
  if (discMesh) discMesh.position.set(camPos.x, B.y - 1.5, camPos.z);
  // الأشياء على الطريق
  poolN = 0; instBegin();
  const base = Math.floor(G.position / G.SEG), N = built.n;
  const PL = instanced('palm', models.palm, 600), LP = instanced('lamp', models.lamp, 400);
  const palmSet = new Set(G.S.palms || []), lampSet = new Set([G.S.lampL, G.S.lampR, G.S.lampFL, G.S.lampFR]);
  for (let n = 0; n < VIEW; n++) {
    const i = base + n; if (i >= N) break; const s = G.segments[i];
    const sz = i * G.SEG;
    for (const sp of s.sprites) {
      const p = at(sz, sp.offset * G.ROADW), yaw = -camYaw;
      if (sp.light !== undefined) { bill(G.S.lightPole, p.x, p.y, p.z, sp.ww * M, -.5, yaw); continue; }
      if (sp.camel !== undefined) { const m = G.MECH[sp.camel]; if (m.done) continue; const q = at(sz, (m.x ?? -1.75) * G.ROADW); bill(G.S.camelSide, q.x, q.y, q.z, sp.ww * M, -.5, yaw); continue; }
      const img = sp.bb ? G.S[sp.bb] : sp.stT !== undefined ? (G.picked[sp.stT] === 1 ? G.S.stTE : G.S.stT[sp.stT]) : sp.stn !== undefined ? (G.picked[sp.stn] === 1 ? G.S.stE[sp.stn] : (Math.floor(G.playT * 2.4) % 2 ? G.S.stW : G.S.st)[sp.stn]) : sp.img;
      if (palmSet.has(img) && PL) { const sc = sp.ww * M / 5.2; if (placeInst(PL, p.x, p.y, p.z, (i * 2.3) % 6.28, sc)) continue; }
      if (lampSet.has(img) && LP) { const flip = sp.offset > 0 ? Math.PI : 0; if (placeInst(LP, p.x, p.y, p.z, -p.th + flip, 1)) continue; }
      const gantry = img === G.S.gantry || img === G.S.bridge || img === G.S.arch;
      bill(img, p.x, p.y, p.z, sp.ww * M, sp.ox ?? -.5, gantry ? -p.th : yaw);
    }
    for (const it of s.items) { if (it.taken) continue; const p = at(sz, it.offset * G.ROADW); bill(it.type === 'star' ? G.S.star : G.S.nitro, p.x, p.y, p.z, (it.type === 'star' ? 230 : 200) * M, -.5, -camYaw, (110 + Math.sin(G.clock * 4 + s.index) * 35) * M); }
    for (const c of s.cars) { const p = at(sz + c.pct * G.SEG, c.offset * G.ROADW); bill(c.img, p.x, p.y, p.z, c.ww * M, -.5, -p.th); }
  }
  if (G.amb && G.amb.z > G.position + G.SEG) { const p = at(G.amb.z, G.amb.x * G.ROADW); bill(G.S.amb, p.x, p.y, p.z, 620 * M, -.5, -p.th); }
  for (let k = poolN; k < pool.length; k++) pool[k].visible = false;
  instEnd();
  // الملعب في آخر الطريق
  stadium3(N);
  // الخلفية: خط الأفق من الكاميرا
  _v.set(camPos.x + Math.sin(camYaw) * 2000, camera.position.y, camPos.z - Math.cos(camYaw) * 2000).project(camera);
  const hz = (1 - _v.y) / 2 * innerHeight;
  drawBg(hz, camYaw);
  renderer.render(scene, camera);
}
function stadium3(N) {
  const img = (typeof G.stadImg!=='undefined'&&G.stadImg) || (typeof G.stadiumBg!=='undefined'&&G.stadiumBg); if (!img) return;
  const key = (G.STAGE || '') + (img.src || img.width);
  const e = at(G.finishZ + G.SEG * 30, 0);
  if (!stadMesh || stadKey !== key) {
    if (stadMesh) scene.remove(stadMesh);
    const tex = img instanceof HTMLCanvasElement ? new THREE.CanvasTexture(img) : new THREE.Texture(img); tex.needsUpdate = true; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height, w = 260, h = w * ih / iw;
    stadMesh = new THREE.Group();
    const pl = new THREE.Mesh(planeGeo, new THREE.MeshBasicMaterial({map: tex, transparent: true, alphaTest: .2, fog: true}));
    pl.scale.set(w, h, 1); stadMesh.add(pl);
    for (const sx of [-.42, -.15, .15, .42]) { const g = new THREE.Sprite(glowSpr); g.scale.set(70, 70, 1); g.position.set(sx * w, h * .92, 2); stadMesh.add(g); }
    scene.add(stadMesh); stadKey = key;
  }
  stadMesh.position.set(e.x, e.y - 2, e.z); stadMesh.rotation.y = -e.th;
}

R3D.active = () => R3D.on && R3D.ready;
R3D.frame = () => { try { frame3(); } catch (err) { console.error(err); R3D.on = false; R3D.failed = true; document.getElementById('g3d') && (document.getElementById('g3d').style.display = 'none'); } };
R3D.canvas = () => glc;
R3D.layers = () => [bgc, glc, document.getElementById('game')];
R3D.init = async () => {
  try {
    const t = document.createElement('canvas').getContext('webgl2'); if (!t) throw new Error('no webgl2');
    make(); await loadModels(); R3D.ready = true; R3D.on = true;
  } catch (e) { R3D.failed = true; console.warn('3D off:', e); }
};
R3D.init();
