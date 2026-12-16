// «باص الفريق» — العرض الثلاثي الأبعاد (three.js).
// محرك اللعب نفسه ما يتغير: الفيزياء والمسارات والنقاط وتحقق السيرفر كلها في index.html.
// هالملف يقرا حالة اللعبة (segments، position، playerX، cars…) ويرسمها كعالم ثلاثي الأبعاد حقيقي،
// والسما والجبال والمعالم البعيدة ترتسم ورا العالم من نفس رسومات اللعبة.
import * as THREE from 'three';
import {GLTFLoader} from './lib/loaders/GLTFLoader.js';
import {mergeGeometries} from './lib/utils/BufferGeometryUtils.js';

const M = 1/250;               // وحدة اللعبة ← متر (حارة 933 وحدة ≈ 3.7 م)
const KC = 0.0011;
const MZ = M * 2.4;            // طول الطريق في الثلاثي الأبعاد: كل شريحة أطول، فالسرعة تبين حقيقية (نفس الوقت ونفس الفيزياء)
const VY = 0.2;               // ارتفاعات التلال في اللعبة مبالغ فيها (ميلان لين 50%)، فنصغرها لميلان شوارع حقيقي             // انحناء اللعبة ← زاوية حقيقية لكل شريحة
const VIEW = 300;              // كم شريحة قدّام ننشط فيها الأشياء
const R3D = window.R3D = {on: false, ready: false, failed: false};
const G = new Proxy({}, {get: (_, k) => window.G3 ? window.G3[k] : undefined});

let renderer, scene, camera, glc, bgc, bg, hemi, sun, fog, wsc, ws;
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
  wsc = document.createElement('canvas'); wsc.id = 'g3ws'; wsc.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;display:block;pointer-events:none;z-index:0'; g.parentNode.insertBefore(wsc, g); ws = wsc.getContext('2d');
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
  const dpr = R3D.pr || (R3D.pr = Math.min(window.devicePixelRatio || 1, window.DPR3 || 1.5));
  renderer.setPixelRatio(dpr); renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth / innerHeight < .7 ? 66 : 55; camera.updateProjectionMatrix();
  bgc.width = Math.round(innerWidth); bgc.height = Math.round(innerHeight);   // الخلفية ناعمة أصلاً، فبدقة 1 توفر على التلفون
  wsc.width = Math.round(innerWidth * Math.min(1.5, window.devicePixelRatio || 1)); wsc.height = Math.round(innerHeight * Math.min(1.5, window.devicePixelRatio || 1));
}

// ===== نماذج =====
const loader = new GLTFLoader();
function load(name) { return new Promise(ok => loader.load('m3d/' + name + '.glb', g => ok(g.scene), undefined, () => ok(null))); }
async function loadModels() {
  const [coach, palm, patrol, suv, lx, sedan] = await Promise.all(['coach', 'palm', 'patrol', 'suv', 'lx600', 'sedan'].map(load));
  // نيسان باترول ولكزس LX: أشهر سيارات شوارع الإمارات، الواجهة لقدّام مثل باقي النماذج
  const turn = (m, a) => { if (!m) return null; const g = new THREE.Group(); m.rotation.y = a; g.add(m); return g; };
  Object.assign(models, {coach, palm, lamp: modernLamp(), patrol, suv, lx: turn(lx, Math.PI), sedan: turn(sedan, 0)});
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
  // ضو الكشافات قدّام الباص على الشارع
  { const hc = document.createElement('canvas'); hc.width = 64; hc.height = 128; const h = hc.getContext('2d'); const g1 = h.createRadialGradient(32, 110, 4, 32, 80, 70); g1.addColorStop(0, 'rgba(255,240,210,.55)'); g1.addColorStop(.5, 'rgba(255,236,200,.22)'); g1.addColorStop(1, 'rgba(255,236,200,0)'); h.fillStyle = g1; h.fillRect(0, 0, 64, 128);
    const hl = new THREE.Mesh(new THREE.PlaneGeometry(7, 20).rotateX(-Math.PI / 2).translate(0, .05, -15.5), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(hc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); busObj.add(hl); }
  crew();
}
// اللاعبين داخل الباص: الفريق قاعد على الكراسي، والثلاثة اللي في المحطات ينضمون أول ما تركّبهم، والسواق قدّام
let crewBody = null, crewHead = null, crewKey = '';
const SEATS = [];
function crew() {
  const body = mergeGeometries([new THREE.BoxGeometry(.46, .62, .3).translate(0, .31, 0), new THREE.BoxGeometry(.42, .16, .46).translate(0, .02, -.2),
    new THREE.BoxGeometry(.12, .42, .14).rotateX(-.5).translate(-.27, .3, -.1), new THREE.BoxGeometry(.12, .42, .14).rotateX(-.5).translate(.27, .3, -.1)].map(g => g.toNonIndexed()));
  const head = new THREE.SphereGeometry(.13, 10, 8).translate(0, .78, 0);
  crewBody = new THREE.InstancedMesh(body, new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .7}), 24);
  crewHead = new THREE.InstancedMesh(head, new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .6}), 24);
  for (const m of [crewBody, crewHead]) { m.frustumCulled = false; m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(24 * 3), 3); busObj.add(m); }
  SEATS.length = 0; SEATS.push([-.62, 1.62, -5.15, 'd']);
  for (let r = 0; r < 9; r++) for (const x of [-.62, .62]) SEATS.push([x, 1.86, -3.9 + r * .95, r]);
}
const SKIN = ['#c98d64', '#a86e4a', '#7c4f33', '#d9a57c', '#8d5a3b'].map(c => new THREE.Color(c));
function crewFrame() {
  if (!crewBody || typeof G.club === 'undefined' || !G.club) return;
  const pk = G.picked || [0, 0, 0], k = G.club.id + pk.join('');
  if (k === crewKey) return; crewKey = k;
  const c1 = new THREE.Color(G.club.c1), dr = new THREE.Color('#e9e4d8');
  // 3 كراسي فاضية للاعبين اللي في المحطات (الحارس، المدافع، المهاجم)
  const wait = [5, 9, 13]; let n = 0;
  SEATS.forEach((st, i) => {
    const j = wait.indexOf(i); if (j >= 0 && pk[j] !== 1) return;
    _e.set(0, 0, 0); _q.setFromEuler(_e); _s.set(1, 1, 1); _p.set(st[0], st[1], st[2]); _m.compose(_p, _q, _s);
    crewBody.setMatrixAt(n, _m); crewHead.setMatrixAt(n, _m); crewBody.setColorAt(n, st[3] === 'd' ? dr : c1); crewHead.setColorAt(n, SKIN[(i * 7) % SKIN.length]); n++;
  });
  for (const m of [crewBody, crewHead]) { m.count = n; m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; }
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
  // انعكاس الكشاف على الشارع المبلول (يطلع بس وقت المطر)
  const rc = document.createElement('canvas'); rc.width = 32; rc.height = 256; const q = rc.getContext('2d'); const rg = q.createLinearGradient(0, 0, 0, 256); rg.addColorStop(0, 'rgba(255,214,150,0)'); rg.addColorStop(.5, 'rgba(255,214,150,.7)'); rg.addColorStop(1, 'rgba(255,214,150,0)'); q.fillStyle = rg; q.fillRect(0, 0, 32, 256);
  const rh = q.createLinearGradient(0, 0, 32, 0); rh.addColorStop(0, 'rgba(0,0,0,1)'); rh.addColorStop(.5, 'rgba(0,0,0,0)'); rh.addColorStop(1, 'rgba(0,0,0,1)'); q.globalCompositeOperation = 'destination-out'; q.fillStyle = rh; q.fillRect(0, 0, 32, 256);
  const wm = new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(rc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}); wm.userData.wet = 1;
  g.add(new THREE.Mesh(new THREE.PlaneGeometry(1.3, 22).rotateX(-Math.PI / 2).translate(3.55, .06, 0), wm));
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
  { const dx = x - camPos.x, dz = z - camPos.z; if (dx * dx + dz * dz < 64) { poolN--; return; } }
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
// لون الأرض حسب المنطقة مثل الإمارات: رصيف وانترلوك في المدن، رمل في الصحرا، صخر في الجبال (بدون عشب أخضر على الشارع)
const GROUND = {city: '#8f8576', oasis: '#a08a62', desert: '#c39a62', dunes: '#c9a066', mountain: '#7d6a58', coast: '#b9a27c', sea: '#b9a27c', gulf: '#b9a27c'};
function zoneCol(s) { return new THREE.Color(GROUND[s.zone] || '#a89270'); }
function build() {
  const N = G.segments.length; if (!N) return;
  P = new Float32Array((N + 1) * 3); TH = new Float32Array(N + 1);
  let x = 0, z = 0, th = 0;
  for (let i = 0; i <= N; i++) {
    const s = G.segments[Math.min(i, N - 1)];
    const y = (i < N ? s.p1.world.y : s.p2.world.y) * M * VY;
    P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z; TH[i] = th;
    if (i < N) { th += s.curve * KC; x += Math.sin(th) * G.SEG * MZ; z -= Math.cos(th) * G.SEG * MZ; }
  }
  const hw = G.ROADW * M, rw = hw * .09;
  // الطريق + الأكتاف + الأرض كشريط واحد لكل نوع
  const mk = (left, right, uvU, perV, colorFn) => {
    const pos = new Float32Array((N + 1) * 2 * 3), uv = new Float32Array((N + 1) * 2 * 2), col = colorFn ? new Float32Array((N + 1) * 2 * 3) : null, idx = [];
    let dist = 0;
    for (let i = 0; i <= N; i++) {
      const cx = P[i * 3], cy = P[i * 3 + 1], cz = P[i * 3 + 2], t = TH[i], rx = Math.cos(t), rz = Math.sin(t);
      pos.set([cx + rx * left, cy, cz + rz * left, cx + rx * right, cy, cz + rz * right], i * 6);
      if (i > 0) dist += G.SEG * MZ;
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
  {const rt = roadTex(G.LANES); roadMesh = new THREE.Mesh(mk(-hw, hw, [0, 1], 12), new THREE.MeshStandardMaterial({map: rt, emissiveMap: rt, roughness: .82, metalness: 0, emissive: 0xffffff, emissiveIntensity: .16}));}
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
  // الطريق يكمل ورا نقطة البداية (عشان الكاميرا اللي ورا الباص ما تشوف فراغ في أول السباق)
  { const L = 90, th0 = TH[0], fx = Math.sin(th0), fz = -Math.cos(th0), cx = P[0] - fx * L / 2, cz = P[2] - fz * L / 2, y = P[1];
    const rt2 = roadMesh.material.map.clone(); rt2.needsUpdate = true; rt2.repeat.set(1, L / 12);
    const road = new THREE.Mesh(new THREE.PlaneGeometry(hw * 2, L).rotateX(-Math.PI / 2), roadMesh.material.clone()); road.material.map = rt2; road.material.emissiveMap = rt2;
    const sc = document.createElement('canvas'); sc.width = 8; sc.height = 64; const sg = sc.getContext('2d'); sg.fillStyle = '#ececec'; sg.fillRect(0, 0, 8, 32); sg.fillStyle = '#c8102e'; sg.fillRect(0, 32, 8, 32);
    const stt = new THREE.CanvasTexture(sc); stt.wrapT = THREE.RepeatWrapping; stt.colorSpace = THREE.SRGBColorSpace; stt.repeat.set(1, L / (G.RUMBLE * 2 * G.SEG * MZ));
    const rm = new THREE.MeshStandardMaterial({map: stt, roughness: .7});
    const r1 = new THREE.Mesh(new THREE.PlaneGeometry(rw, L).rotateX(-Math.PI / 2).translate(-hw - rw / 2, .01, 0), rm), r2 = new THREE.Mesh(new THREE.PlaneGeometry(rw, L).rotateX(-Math.PI / 2).translate(hw + rw / 2, .01, 0), rm);
    const gb = new THREE.Mesh(new THREE.PlaneGeometry(840, L).rotateX(-Math.PI / 2).translate(0, -.03, 0), new THREE.MeshStandardMaterial({color: zoneCol(G.segments[0]), map: gt, roughness: 1, emissive: 0x2a2620, emissiveIntensity: .5}));
    for (const m of [road, r1, r2, gb]) { m.position.set(cx, y, cz); m.rotation.y = -th0; scene.add(m); extra.push(m); } }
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


// ===== التكاسي حسب الإمارة =====
// دبي: جسم بيج وسقف أحمر (مؤسسة دبي للتاكسي) · أبوظبي: فضي وعلامة صفرا فوق · الشارقة وعجمان: أبيض وعلامة فوق
function taxiKey() { const c = (G.TH && G.TH.city) || ''; return /دبي|حتا/.test(c) ? 'taxiDxb' : /الشارقة|خورفكان|كلباء|عجمان/.test(c) ? 'taxiShj' : 'taxiAuh'; }
const TAXI = {taxiDxb: {body: '#d6c39b', roof: '#b3122a', sign: '#ffffff'}, taxiAuh: {body: '#b9bdc2', roof: null, sign: '#f2c230'}, taxiShj: {body: '#eeeeea', roof: null, sign: '#f2c230'}};
function taxiModel(k) {
  if (models[k]) return models[k]; const base = models.sedan; if (!base) return null; const T = TAXI[k], g = base.clone(true);
  g.traverse(o => { if (!o.isMesh) return; const m0 = Array.isArray(o.material) ? o.material[0] : o.material; if (!m0 || m0.name !== 'Clearcoat') return;
    const m = new THREE.MeshStandardMaterial({color: T.body, roughness: .35, metalness: .25});
    if (T.roof) { const rc = new THREE.Color(T.roof); m.onBeforeCompile = sh => { sh.uniforms.uR = {value: rc};
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP;varying vec3 vON;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;vON=normal;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP;varying vec3 vON;uniform vec3 uR;').replace('#include <color_fragment>', '#include <color_fragment>\nif(vOP.y>1.25&&vON.y>0.55)diffuseColor.rgb=uR;'); };
      m.customProgramCacheKey = () => 'taxiroof'; }
    o.material = m; });
  const sign = new THREE.Mesh(new THREE.BoxGeometry(.75, .2, .28).translate(0, 1.62, .15), new THREE.MeshStandardMaterial({color: T.sign, emissive: T.sign, emissiveIntensity: .7})); g.add(sign);
  return models[k] = g;
}
// ===== البنايات ثلاثية الأبعاد: واجهات حجر وزجاج مثل مدن الإمارات، والشبابيك تنور بالليل =====
let bldMesh = null, bldN = 0;
const BLDC = ['#d8c6a3', '#cdb28b', '#e6e1d6', '#c9a27c', '#bfb7a8', '#d2c09c'].map(c => new THREE.Color(c)), GLASSC = ['#5f8496', '#6d8f8a', '#4f6f86'].map(c => new THREE.Color(c));
function bldInit() {
  const m = new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .85, metalness: 0});
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;varying vec3 vNn;varying float vSeed;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vP=position*sc;vNn=normal;vSeed=instanceMatrix[3].x*.137+instanceMatrix[3].z*.071;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;varying vec3 vNn;varying float vSeed;float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+vSeed)*43758.5453);}')
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec3 winE=vec3(0.0);
        if(abs(vNn.y)<0.5){
          float u=abs(vNn.x)>0.5?vP.z:vP.x; float v=vP.y;
          vec2 cell=floor(vec2(u/3.1,v/3.4)); vec2 f=fract(vec2(u/3.1,v/3.4));
          float top=step(v, vP.y*0.0+1e5);
          if(v<3.6){ float shop=step(0.08,f.x)*step(f.x,0.92)*step(0.12,v/3.6)*step(v/3.6,0.8); vec3 sc2=mix(vec3(.85,.9,1.0),vec3(1.0,.85,.6),h21(cell+3.0)); winE=sc2*shop*step(0.3,h21(cell+7.0))*1.1; diffuseColor.rgb=mix(diffuseColor.rgb*0.55,vec3(.06,.07,.08),shop); }
          else { float w=step(0.22,f.x)*step(f.x,0.78)*step(0.28,f.y)*step(f.y,0.82); float lit=step(0.64,h21(cell)); diffuseColor.rgb=mix(diffuseColor.rgb*0.72,vec3(.05,.07,.1)+0.05*f.y,w); winE=w*lit*mix(vec3(1.0,.74,.42),vec3(.92,.9,.82),h21(cell+1.0))*0.75; }
        } else { diffuseColor.rgb*=0.62; }`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=winE;');
  };
  m.customProgramCacheKey = () => 'bld3';
  bldMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, .5, 0), m, 260); bldMesh.count = 0; bldMesh.frustumCulled = false;
  bldMesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(260 * 3), 3); scene.add(bldMesh);
}
function bldBegin() { if (!bldMesh) bldInit(); bldN = 0; }
function bld3(i, sp, p) {
  if (bldN >= 260) return false; const hsh = x => { const s = Math.sin(i * 12.9898 + x * 78.233) * 43758.5453; return s - Math.floor(s); };
  const dxb = /dxb/.test((G.TH && G.TH.far) || '') || /دبي/.test((G.TH && G.TH.city) || '');
  const w = 13 + hsh(1) * 12, d = 12 + hsh(2) * 8, glass = dxb && hsh(5) > .55;
  const fl = dxb ? 6 + Math.floor(hsh(3) * (hsh(4) > .7 ? 30 : 12)) : 3 + Math.floor(hsh(3) * 6), h = 3.6 + fl * 3.4;
  const side = Math.sign(sp.offset) || 1, lat = side * (Math.abs(sp.offset) * G.ROADW * M + d / 2 + 2), q = at(i * G.SEG, lat / M);
  _e.set(0, -q.th, 0); _q.setFromEuler(_e); _s.set(w, h, d); _p.set(q.x, q.y - .2, q.z); _m.compose(_p, _q, _s); bldMesh.setMatrixAt(bldN, _m);
  bldMesh.setColorAt(bldN, glass ? GLASSC[Math.floor(hsh(6) * 3)] : BLDC[Math.floor(hsh(6) * BLDC.length)]); bldN++; return true;
}
function bldEnd() { if (!bldMesh) return; bldMesh.count = bldN; bldMesh.instanceMatrix.needsUpdate = true; if (bldMesh.instanceColor) bldMesh.instanceColor.needsUpdate = true; }
const CARMAP = {patrol: 'patrol', lc: 'lx', range: 'suv', jetour: 'patrol', vtc: 'lx'};
// ===== المطر ثلاثي الأبعاد: قطرات حول الكاميرا، شارع مبلول، رشاش ورا الباص، برق بعيد، ومساحات في الكابينة =====
let rainObj = null, spray = [], sprayTex = null, flash = 0, nextBolt = 0, bolt = null, lastBz = 0, drops = [], wipeA = 0;
const rainU = {uT: {value: 0}, uCam: {value: new THREE.Vector3()}, uA: {value: 0}};
function rain3(t, amt) {
  if (!rainObj) {
    const N = 2600, pos = new Float32Array(N * 6), end = new Float32Array(N * 2);
    for (let i = 0; i < N; i++) { const x = Math.random() * 70, y = Math.random() * 30, z = Math.random() * 90; pos.set([x, y, z, x, y, z], i * 6); end[i * 2 + 1] = 1; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aEnd', new THREE.BufferAttribute(end, 1));
    const m = new THREE.ShaderMaterial({uniforms: rainU, transparent: true, depthWrite: false,
      vertexShader: 'uniform float uT;uniform vec3 uCam;attribute float aEnd;varying float vE;void main(){vE=aEnd;vec3 p=position;vec3 w;w.x=uCam.x+mod(p.x-uCam.x,70.0)-35.0;w.z=uCam.z+mod(p.z-uCam.z,90.0)-45.0;w.y=uCam.y-12.0+mod(p.y-uT*24.0,30.0);w.y-=aEnd*1.3;w.x+=aEnd*0.12;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.0);}',
      fragmentShader: 'uniform float uA;varying float vE;void main(){gl_FragColor=vec4(0.78,0.84,0.95,uA*(0.15+0.45*vE));}'});
    rainObj = new THREE.LineSegments(g, m); rainObj.frustumCulled = false; scene.add(rainObj);
  }
  rainObj.visible = amt > 0; rainU.uT.value = t; rainU.uCam.value.copy(camera.position); rainU.uA.value = .55 * amt;
}
function spray3(bz, amt, dt) {
  if (!sprayTex) { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const r = g.createRadialGradient(32, 32, 2, 32, 32, 32); r.addColorStop(0, 'rgba(220,226,235,.55)'); r.addColorStop(1, 'rgba(220,226,235,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); sprayTex = new THREE.SpriteMaterial({map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, fog: true}); }
  const v = (bz - lastBz) / Math.max(dt, 1e-3) * MZ; lastBz = bz;
  if (amt > 0 && v > 4 && G.state === 'play') for (const sx of [-1, 1]) { let p = spray.find(o => o.userData.life <= 0); if (!p) { if (spray.length > 60) continue; p = new THREE.Sprite(sprayTex.clone()); scene.add(p); spray.push(p); }
    const w = at(bz - 5.6 / MZ, G.playerX * G.ROADW + sx * 1.05 / M); p.position.set(w.x, w.y + .35, w.z); p.userData.life = .5; p.userData.v = Math.min(1, v / 30); p.visible = true; }
  for (const p of spray) { if (p.userData.life <= 0) { p.visible = false; continue; } p.userData.life -= dt; const k = 1 - p.userData.life / .5; p.scale.setScalar((1 + k * 3) * p.userData.v * 1.6); p.position.y += dt * 1.2; p.material.opacity = (1 - k) * .8; }
}
function lightning(t, dt, amt) {
  if (amt <= 0) { flash = 0; return; }
  if (!nextBolt) nextBolt = t + 4 + Math.random() * 6;
  if (t > nextBolt) { nextBolt = t + 7 + Math.random() * 9; flash = 1; bolt = {x: .15 + Math.random() * .7, seed: Math.random() * 1000, t: .35}; }
  flash = Math.max(0, flash - dt * 2.6); if (bolt) { bolt.t -= dt; if (bolt.t <= 0) bolt = null; }
}
function drawBolt(hz) {
  if (!bolt) return; const w = bgc.width, k = w / innerWidth; let x = bolt.x * w, y = 0, s = bolt.seed;
  const rnd = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
  bg.save(); bg.strokeStyle = 'rgba(235,240,255,' + Math.min(1, bolt.t * 4) + ')'; bg.lineWidth = 2.2 * k; bg.shadowColor = '#bcd0ff'; bg.shadowBlur = 18 * k; bg.beginPath(); bg.moveTo(x, y);
  while (y < hz * k * .9) { x += (rnd() - .5) * 38 * k; y += (14 + rnd() * 22) * k; bg.lineTo(x, y); }
  bg.stroke(); bg.restore();
}
// الكابينة: طبلون، وقطرات على الزجاج ومساحتين وقت المطر
function cab2d(on, amt, dt) {
  const w = wsc.width, h = wsc.height, k = w / innerWidth;
  if (!on) { if (cab2d.drawn) { ws.clearRect(0, 0, w, h); cab2d.drawn = false; } drops.length = 0; return; }
  ws.clearRect(0, 0, w, h); cab2d.drawn = true;
  if (amt > 0) {
    for (let i = 0; i < 40 * amt * dt * 6; i++) drops.push({x: Math.random() * w, y: Math.random() * h * .78, r: (1.5 + Math.random() * 3.5) * k, a: 0});
    if (drops.length > 260) drops.splice(0, drops.length - 260);
    wipeA += dt * 2.3; const ang = Math.sin(wipeA) * 1.15, piv = [[w * .28, h * .8], [w * .76, h * .8]], L = h * .62;
    drops = drops.filter(d => { for (const [px, py] of piv) { const a = Math.atan2(d.x - px, py - d.y), r = Math.hypot(d.x - px, d.y - py); if (r < L && Math.abs(a - ang) < .06) return false; } return true; });
    for (const d of drops) { d.a = Math.min(1, d.a + dt * 4); const g = ws.createRadialGradient(d.x - d.r * .3, d.y - d.r * .3, 0, d.x, d.y, d.r); g.addColorStop(0, 'rgba(255,255,255,' + .55 * d.a + ')'); g.addColorStop(.6, 'rgba(160,175,200,' + .18 * d.a + ')'); g.addColorStop(1, 'rgba(20,25,35,' + .25 * d.a + ')'); ws.fillStyle = g; ws.beginPath(); ws.arc(d.x, d.y, d.r, 0, 7); ws.fill(); }
    ws.strokeStyle = '#0b0d10'; ws.lineCap = 'round';
    for (const [px, py] of piv) { ws.lineWidth = 7 * k; ws.beginPath(); ws.moveTo(px, py); ws.lineTo(px + Math.sin(ang) * L, py - Math.cos(ang) * L); ws.stroke(); }
  }
  // الأعمدة على الجنبين والطبلون
  ws.fillStyle = '#07090c';
  ws.beginPath(); ws.moveTo(0, 0); ws.lineTo(w * .06, 0); ws.lineTo(w * .02, h * .8); ws.lineTo(0, h * .8); ws.fill();
  ws.beginPath(); ws.moveTo(w, 0); ws.lineTo(w * .94, 0); ws.lineTo(w * .98, h * .8); ws.lineTo(w, h * .8); ws.fill();
  const dg = ws.createLinearGradient(0, h * .74, 0, h); dg.addColorStop(0, '#1b2028'); dg.addColorStop(1, '#05070a'); ws.fillStyle = dg;
  ws.beginPath(); ws.moveTo(0, h * .79); ws.quadraticCurveTo(w * .5, h * .73, w, h * .79); ws.lineTo(w, h); ws.lineTo(0, h); ws.fill();
  ws.strokeStyle = 'rgba(215,180,101,.55)'; ws.lineWidth = 1.5 * k; ws.beginPath(); ws.moveTo(0, h * .79); ws.quadraticCurveTo(w * .5, h * .73, w, h * .79); ws.stroke();
  ws.strokeStyle = '#11151b'; ws.lineWidth = 16 * k; ws.beginPath(); ws.arc(w * .3, h * 1.02, w * .26, Math.PI * 1.15, Math.PI * 1.85); ws.stroke();
}

// أي جزء إضافي يطيح بخطأ ينطفي بروحه، والعرض الثلاثي الأبعاد يكمل
const BROKEN = {};
function safe(name, fn) { if (BROKEN[name]) return; try { fn(); } catch (err) { BROKEN[name] = 1; console.error('3D part off:', name, err); gcount('r3d-part-' + name + '-' + String(err && err.message || err).replace(/[^a-zA-Z0-9]+/g, '-').slice(0, 40)); } }
// ===== كل إطار =====
const _v = new THREE.Vector3();
function frame3() {
  if (!built || built.segs !== G.segments || built.n !== G.segments.length || built.roadw !== G.ROADW) build();
  if (!built) return;
  paintBus(); safe('crew', crewFrame);
  // الطقس واللون
  const fc = new THREE.Color(G.curFog || '#4a3a55'); fog.color.copy(fc);
  const E = (typeof G.ENV !== 'undefined' && G.ENV) || {}, wet = E.wx === 'rain' ? (E.rain || .6) : 0;
  const wx = G.wxAmt || 0; fog.near = 140 * (1 - .75 * wx); fog.far = 620 * (1 - .6 * wx);
  const sunset = typeof G.ENV!=='undefined' && G.ENV.look === 'sunset';
  hemi.intensity = sunset ? 2.0 : 1.55; sun.intensity = sunset ? 2.6 : 1.4; sun.color.set(sunset ? 0xffa060 : 0xbfa8ff);
  // الباص
  const bz = G.position + G.PLAYERZ, B = at(bz, G.playerX * G.ROADW);
  if (busObj) {
    busObj.position.set(B.x, B.y, B.z);
    // اتجاه الباص من حركته الحقيقية: لما يغيّر المسار يلف بزاوية واقعية، ويميل شوي
    { const lat = G.playerX * G.ROADW * M, dt3 = Math.max(1 / 120, Math.min(.1, (performance.now() - (frame3.bt || performance.now())) / 1000 || 1 / 60)); frame3.bt = performance.now();
      const latV = G.state === 'play' ? (lat - (frame3.lat ?? lat)) / dt3 : 0; frame3.lat = lat; const fwd = Math.max(5, frame3.v || 0);
      const tgt = Math.max(-.07, Math.min(.07, -Math.atan2(latV, fwd) * .35)), k = Math.min(1, dt3 * 9); frame3.yaw = (frame3.yaw || 0) + (tgt - (frame3.yaw || 0)) * k;
      frame3.roll = (frame3.roll || 0) + (Math.max(-.02, Math.min(.02, latV * .004)) - (frame3.roll || 0)) * k;
      // تعليق الباص: يغطس قدّام مع الفرامل ويرتفع مع التسارع، واهتزاز خفيف من الشارع حسب السرعة
      const vv = frame3.v || 0, acc = (vv - (frame3.vp ?? vv)) / dt3; frame3.vp = vv;
      frame3.pitch = (frame3.pitch || 0) + (Math.max(-.035, Math.min(.03, acc * .004)) - (frame3.pitch || 0)) * Math.min(1, dt3 * 5);
      const tt = performance.now() / 1000, sv = Math.min(1, vv / 40), bob = G.state === 'play' ? (Math.sin(tt * 17) * .012 + Math.sin(tt * 29.3) * .007) * sv : 0;
      busObj.position.y += bob; busObj.rotation.order = 'YXZ';
      busObj.rotation.set(frame3.pitch + bob * .4, -B.th + frame3.yaw, frame3.roll); }
    if (brakeMat) brakeMat.emissiveIntensity = G.keys.brake && G.state === 'play' ? 5 : 1.2;
  }
  // الكاميرا: ورا الباص وفوقه، وتلحقه بنعومة
  const cam = R3D.cam, lx = G.playerX * G.ROADW, now = performance.now(), dt = Math.min(.1, (now - (frame3.t || now)) / 1000); frame3.t = now;
  let tgtPos, tgtLook, snap = !camInit || G.state === 'menu' || G.state === 'count';
  if (G.state === 'finish' && G.won) {
    // لقطة الوصول: الكاميرا تلف من ورا الباص لقدّامه والملعب ورا
    const k = Math.min(1, Math.max(0, 1 - (G.finishT || 0) / 1.8)), a = k * k * (3 - 2 * k), ang = Math.PI * (.08 + .8 * a), sd = lx > 0 ? -1 : 1, lat = Math.max(-G.ROADW * .92, Math.min(G.ROADW * .92, lx + sd * Math.sin(ang) * 6.5 / M)), side = at(bz - Math.cos(ang) * 17 / MZ, lat);
    tgtPos = new THREE.Vector3(side.x, side.y + 5 - 2.6 * a, side.z); const lk = at(bz + 14 / MZ * a, lx); tgtLook = new THREE.Vector3(lk.x, lk.y + 1.8 + 3.5 * a, lk.z);
    if (!frame3.fin) { frame3.fin = 1; } busObj && (busObj.visible = true);
  } else if (cam === 'inspect') {
    const sd = at(bz - 4 / MZ, lx + 11 / M), lk = at(bz, lx); tgtPos = new THREE.Vector3(sd.x, sd.y + 3.2, sd.z); tgtLook = new THREE.Vector3(lk.x, lk.y + 1.8, lk.z); snap = true;
  } else if (cam === 'cab') {
    const f = at(bz + 5.4 / MZ, lx), a2 = at(bz + 60 / MZ, lx * .7); tgtPos = new THREE.Vector3(f.x, f.y + 2.75, f.z); tgtLook = new THREE.Vector3(a2.x, a2.y + 2.2, a2.z); snap = true;
  } else if (cam === 'drone') {
    const b = at(bz - 34 / MZ, lx * .6), a2 = at(bz + 30 / MZ, lx * .3); tgtPos = new THREE.Vector3(b.x, b.y + 24, b.z); tgtLook = new THREE.Vector3(a2.x, a2.y, a2.z);
  } else {
    const cl = Math.max(-G.ROADW * 1.05, Math.min(G.ROADW * 1.05, lx * .95)), back = at(bz - 15.5 / MZ, cl), ahead = at(bz + 38 / MZ, lx * .4); tgtPos = new THREE.Vector3(back.x, back.y + 5.5, back.z); tgtLook = new THREE.Vector3(ahead.x, ahead.y + 1.4, ahead.z);
  }
  if (G.state !== 'finish') frame3.fin = 0;
  if (busObj) busObj.visible = !(cam === 'cab' && G.state !== 'finish');
  // إحساس السرعة: زاوية الكاميرا توسع شوي كل ما زادت السرعة
  { const v = (bz - (frame3.pz ?? bz)) / Math.max(dt, 1e-3) * MZ; frame3.pz = bz; frame3.v = (frame3.v || 0) * .9 + (G.state === 'play' ? Math.max(0, v) : 0) * .1;
    const base = innerWidth / innerHeight < .7 ? 66 : 55, f = base + Math.min(8, frame3.v * .15); if (Math.abs(camera.fov - f) > .05) { camera.fov = f; camera.updateProjectionMatrix(); } }
  if (snap) { camPos.copy(tgtPos); camLook.copy(tgtLook); camInit = true; }
  else { camPos.lerp(tgtPos, 1 - Math.exp(-dt * (G.state === 'finish' ? 6 : 14))); camLook.lerp(tgtLook, 1 - Math.exp(-dt * (G.state === 'finish' ? 6 : 16))); }
  const sh = (G.shake || 0) > 0 && G.state === 'play' ? G.shake : 0;
  camera.position.set(camPos.x + (Math.random() - .5) * sh * .5, camPos.y + (Math.random() - .5) * sh * .4, camPos.z);
  camera.lookAt(camLook);
  camYaw = Math.atan2(camLook.x - camPos.x, -(camLook.z - camPos.z));
  sun.position.set(camPos.x - 120, camPos.y + 60, camPos.z + 80); sun.target.position.copy(camLook);
  if (discMesh) discMesh.position.set(camPos.x, B.y - 1.5, camPos.z);
  // الأشياء على الطريق
  poolN = 0; instBegin();
  const base = Math.floor(G.position / G.SEG), N = built.n;
  const PL = instanced('palm', models.palm, 600), LP = instanced('lamp', models.lamp, 400);
  bldBegin(); const bldSet = new Set(G.S.bld || []);
  const palmSet = new Set(G.S.palms || []), lampSet = new Set([G.S.lampL, G.S.lampR, G.S.lampFL, G.S.lampFR]);
  for (let n = 0; n < VIEW; n++) {
    const i = base + n; if (i >= N) break; const s = G.segments[i];
    const sz = i * G.SEG;
    for (const sp of s.sprites) {
      const p = at(sz, sp.offset * G.ROADW), yaw = -camYaw;
      if (sp.light !== undefined) { bill(G.S.lightPole, p.x, p.y, p.z, sp.ww * M, -.5, yaw); continue; }
      if (sp.camel !== undefined) { const m = G.MECH[sp.camel]; if (m.done) continue; const q = at(sz, (m.x ?? -1.75) * G.ROADW); bill(G.S.camelSide, q.x, q.y, q.z, sp.ww * M, -.5, yaw); continue; }
      const img = sp.bb ? G.S[sp.bb] : sp.stT !== undefined ? (G.picked[sp.stT] === 1 ? G.S.stTE : G.S.stT[sp.stT]) : sp.stn !== undefined ? (G.picked[sp.stn] === 1 ? G.S.stE[sp.stn] : (Math.floor(G.playT * 2.4) % 2 ? G.S.stW : G.S.st)[sp.stn]) : sp.img;
      if (palmSet.has(img) && n > 170) continue;   // النخل البعيد يختفي في الضباب، فما نرسمه
      if (palmSet.has(img) && PL) { const sc = sp.ww * M / 5.2; if (placeInst(PL, p.x, p.y, p.z, (i * 2.3) % 6.28, sc)) continue; }
      if (bldSet.has(img) && bld3(i, sp, p)) continue;
      if (lampSet.has(img) && LP) { const flip = sp.offset > 0 ? Math.PI : 0; if (placeInst(LP, p.x, p.y, p.z, -p.th + flip, 1)) continue; }
      const gantry = img === G.S.gantry || img === G.S.bridge || img === G.S.arch;
      bill(img, p.x, p.y, p.z, sp.ww * M, sp.ox ?? -.5, gantry ? -p.th : yaw);
    }
    for (const it of s.items) { if (it.taken) continue; const p = at(sz, it.offset * G.ROADW); bill(it.type === 'star' ? G.S.star : G.S.nitro, p.x, p.y, p.z, (it.type === 'star' ? 230 : 200) * M, -.5, -camYaw, (110 + Math.sin(G.clock * 4 + s.index) * 35) * M); }
    for (const c of s.cars) { let cz = sz + c.pct * G.SEG, cl = c.offset * G.ROADW;
      // الصدمة تبين واقعية: السيارة ما تدخل في الباص، تندف لقدّام أو على الجنب
      { const dz = (cz - bz) * MZ, dx = (cl - G.playerX * G.ROADW) * M, HW = 2.6, HL = (dz >= 0 ? 8.8 : 8.4);
        if (Math.abs(dx) < HW && Math.abs(dz) < HL) { if (Math.abs(dx) < 1.5) cz = dz < -5 ? bz - HL / MZ : bz + HL / MZ; else cl = G.playerX * G.ROADW + Math.sign(dx || 1) * HW / M; } }
      const p = at(cz, cl), mn = c.type === 'taxi' ? taxiKey() : CARMAP[c.type], I = mn && instanced('car_' + mn, mn.startsWith('taxi') ? taxiModel(mn) : models[mn], 160);
      if (I && placeInst(I, p.x, p.y, p.z, -p.th + Math.PI, 1)) continue; bill(c.img, p.x, p.y, p.z, c.ww * M, -.5, -p.th); }
  }
  if (G.amb && G.amb.z > G.position + G.SEG) { const p = at(G.amb.z, G.amb.x * G.ROADW); bill(G.S.amb, p.x, p.y, p.z, 620 * M, -.5, -p.th); }
  for (let k = poolN; k < pool.length; k++) pool[k].visible = false;
  instEnd(); bldEnd();
  // المطر
  safe('rain', () => { rain3(G.clock || 0, wet); spray3(bz, wet, dt); lightning(G.clock || 0, dt, wet); });
  hemi.intensity += flash * 2.2; ambW(wet);
  for (const k in inst) for (const im of inst[k].parts) if (im.material.userData && im.material.userData.wet) im.visible = wet > 0;
  safe('cab', () => cab2d(cam === 'cab' && G.state !== 'finish' && G.state !== 'menu', wet, dt));
  // يوم المباراة
  safe('day', () => { buildDay(); dayFrame(G.clock || 0); }); safe('escort', () => escort(bz, G.clock || 0)); safe('ghost', ghost3);
  // الملعب في آخر الطريق
  stadium3(N);
  // الخلفية: خط الأفق من الكاميرا
  _v.set(camPos.x + Math.sin(camYaw) * 2000, camera.position.y, camPos.z - Math.cos(camYaw) * 2000).project(camera);
  const hz = (1 - _v.y) / 2 * innerHeight;
  drawBg(hz, camYaw); if (wet) { drawBolt(hz); if (flash > 0) { bg.fillStyle = 'rgba(210,220,255,' + flash * .35 + ')'; bg.fillRect(0, 0, bgc.width, bgc.height); } }
  renderer.render(scene, camera);
}
function ambW(wet) { if (!roadMesh) return; const m = roadMesh.material; m.emissiveIntensity = wet ? .09 : .16; m.roughness = wet ? .3 : .82; m.metalness = wet ? .25 : 0; m.color.setScalar(wet ? .72 : 1); }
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
  stadMesh.position.set(e.x, e.y - 2, e.z); stadMesh.rotation.y = -e.th; safe('lights', () => lights3(e, stadMesh.children[0].scale.x, stadMesh.children[0].scale.y));
}

// ===== يوم المباراة: أعلام الناديين، لوحات المباراة، الجماهير، سيارات المشجعين، المرافقة، أنوار الملعب =====
const CREST = {};
function crest(id) { if (CREST[id] !== undefined) return CREST[id]; const im = new Image(); CREST[id] = null; im.onload = () => { CREST[id] = im; dayKey = ''; }; im.src = '/tashkila/assets/crests/' + id + '.png'; return null; }
function lum(h) { const c = new THREE.Color(h); return .299 * c.r + .587 * c.g + .114 * c.b; }
function flagTex(cl) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d');
  g.fillStyle = cl.c1; g.fillRect(0, 0, 256, 160);
  g.fillStyle = cl.c3 || cl.c2; g.fillRect(0, 128, 256, 32); g.fillStyle = cl.c2; g.fillRect(0, 120, 256, 8);
  const im = crest(cl.id); if (im) { const h = 96, w = h * im.naturalWidth / im.naturalHeight; g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(128, 60, 54, 0, 7); g.fill(); g.drawImage(im, 128 - w / 2 * .8, 60 - h / 2 * .8, w * .8, h * .8); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const waveU = {t: {value: 0}};
function waveMat(map) {
  const m = new THREE.MeshStandardMaterial({map, side: THREE.DoubleSide, roughness: .85});
  m.onBeforeCompile = sh => { sh.uniforms.uT = waveU.t; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat k = max(0.0, position.x - xMin);\ntransformed.z += sin(k * 2.6 - uT * 5.0 + position.y) * 0.13 * k;').replace('xMin', '0.0'); };
  return m;
}
function flagModel(cl, w, h, poleH) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.CylinderGeometry(.05, .07, poleH, 8).translate(0, poleH / 2, 0), new THREE.MeshStandardMaterial({color: 0xcfd3d8, metalness: .8, roughness: .3})));
  g.add(new THREE.Mesh(new THREE.PlaneGeometry(w, h, 14, 2).translate(w / 2 + .05, poleH - h / 2 - .1, 0), waveMat(flagTex(cl))));
  return g;
}
function posterTex(home, away, st, kick) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  const bgd = g.createLinearGradient(0, 0, 1024, 512); bgd.addColorStop(0, '#0b1830'); bgd.addColorStop(1, '#162c4d'); g.fillStyle = bgd; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = home.c1; g.fillRect(0, 0, 512, 16); g.fillStyle = away.c1; g.fillRect(512, 0, 512, 16);
  g.strokeStyle = '#D7B465'; g.lineWidth = 8; g.strokeRect(10, 26, 1004, 476);
  g.fillStyle = '#D7B465'; g.font = '800 54px "Readex Pro", sans-serif'; g.textAlign = 'center'; g.direction = 'rtl'; g.fillText('يوم المباراة', 512, 106);
  const ci = (cl, x) => { g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(x, 250, 96, 0, 7); g.fill(); const im = crest(cl.id); if (im) { const h = 150, w = h * im.naturalWidth / im.naturalHeight; g.drawImage(im, x - w / 2, 250 - h / 2, w, h); }
    g.fillStyle = '#fff'; g.font = '800 46px "Readex Pro", sans-serif'; g.fillText(cl.name, x, 410); };
  if (home.id !== away.id) { ci(home, 784); ci(away, 240); g.fillStyle = '#fff'; g.font = '800 64px "Readex Pro", sans-serif'; g.fillText(kick, 512, 272); }
  else { ci(home, 700); g.fillStyle = '#fff'; g.font = '800 60px "Readex Pro", sans-serif'; g.fillText(kick, 330, 230); g.font = '700 40px "Readex Pro", sans-serif'; g.fillStyle = '#D7B465'; g.fillText('الجمهور ينتظر الباص', 330, 300); }
  g.fillStyle = '#D7B465'; g.font = '700 34px "Readex Pro", sans-serif'; g.fillText(st, 512, 470);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function posterModel(tex) {
  const g = new THREE.Group(), metal = new THREE.MeshStandardMaterial({color: 0x6f747c, metalness: .7, roughness: .4});
  for (const x of [-2.6, 2.6]) g.add(new THREE.Mesh(new THREE.BoxGeometry(.22, 4.2, .22).translate(x, 2.1, 0), metal));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(8.4, 4.3, .25).translate(0, 6.1, -.15), metal));
  g.add(new THREE.Mesh(new THREE.PlaneGeometry(8.2, 4.1).translate(0, 6.1, 0), new THREE.MeshStandardMaterial({map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: .55, roughness: .6})));
  return g;
}
// مشجع بسيط: جسم ورأس ويدين مرفوعة (لون النادي لكل نسخة)
function fanGeo() {
  const parts = [new THREE.CylinderGeometry(.22, .26, 1.0, 6, 1, true).translate(0, .95, 0), new THREE.SphereGeometry(.17, 6, 4).translate(0, 1.62, 0),
    new THREE.CylinderGeometry(.06, .06, .62, 4, 1, true).rotateZ(.45).translate(-.33, 1.6, 0), new THREE.CylinderGeometry(.06, .06, .62, 4, 1, true).rotateZ(-.45).translate(.33, 1.6, 0),
    new THREE.CylinderGeometry(.09, .09, .5, 4, 1, true).translate(-.1, .25, 0), new THREE.CylinderGeometry(.09, .09, .5, 4, 1, true).translate(.1, .25, 0)];
  return mergeGeometries(parts.map(p => p.toNonIndexed()));
}
let fanMesh = null;
function fans(max) {
  if (fanMesh) return fanMesh;
  fanMesh = new THREE.InstancedMesh(fanGeo(), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: .8}), max);
  fanMesh.count = 0; fanMesh.frustumCulled = false; fanMesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3); scene.add(fanMesh); return fanMesh;
}
// دراجة شرطة: هيكل أبيض وأخضر، وشرطي، وأنوار زرقا وحمرا تومض
function policeBike() {
  const g = new THREE.Group(), wh = new THREE.MeshStandardMaterial({color: 0xf4f4f4, roughness: .3, metalness: .2}), dk = new THREE.MeshStandardMaterial({color: 0x15181c, roughness: .6}), gr = new THREE.MeshStandardMaterial({color: 0x0a6b3a, roughness: .4});
  for (const z of [-.75, .75]) g.add(new THREE.Mesh(new THREE.TorusGeometry(.32, .1, 8, 16).rotateY(Math.PI / 2).translate(0, .34, z), dk));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(.42, .5, 1.5).translate(0, .78, 0), wh));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(.44, .12, 1.52).translate(0, .66, 0), gr));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(.5, .45, .36).translate(0, 1.15, -.62), wh));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(.38, .6, .3).translate(0, 1.38, .2), new THREE.MeshStandardMaterial({color: 0x2a3a2a, roughness: .7})));
  g.add(new THREE.Mesh(new THREE.SphereGeometry(.17, 10, 8).translate(0, 1.82, .12), wh));
  const bl = new THREE.MeshBasicMaterial({color: 0x2f6bff}), rd = new THREE.MeshBasicMaterial({color: 0xff2a2a});
  const L1 = new THREE.Mesh(new THREE.BoxGeometry(.12, .1, .1).translate(-.16, 1.42, -.68), bl), L2 = new THREE.Mesh(new THREE.BoxGeometry(.12, .1, .1).translate(.16, 1.42, -.68), rd);
  g.add(L1, L2); const s1 = new THREE.Sprite(new THREE.SpriteMaterial({map: glowSpr.map, color: 0x3d7bff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false})), s2 = new THREE.Sprite(new THREE.SpriteMaterial({map: glowSpr.map, color: 0xff3030, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}));
  s1.position.set(-.16, 1.42, -.7); s2.position.set(.16, 1.42, -.7); s1.scale.set(2.4, 2.4, 1); s2.scale.set(2.4, 2.4, 1); g.add(s1, s2);
  g.userData.fl = [L1, L2, s1, s2]; g.scale.setScalar(1.05); return g;
}
let day = null, dayKey = '', bikes = [], ghostObj = null, ghostMats = [], ghostLbl = null, ghostKey = '', masts = null;
// نسخ ثابتة كثيرة من نفس النموذج = رسمة وحدة لكل جزء (أخف بوايد على التلفون)
function staticInst(model, list) {
  const out = []; if (!list.length) return out; model.updateMatrixWorld(true);
  model.traverse(o => { if (!o.isMesh) return; const im = new THREE.InstancedMesh(o.geometry, o.material, list.length);
    list.forEach((m, i) => im.setMatrixAt(i, m.clone().multiply(o.matrixWorld))); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); scene.add(im); out.push(im); });
  return out;
}
function mat4(x, y, z, yaw) { _e.set(0, yaw, 0); _q.setFromEuler(_e); _s.set(1, 1, 1); _p.set(x, y, z); return new THREE.Matrix4().compose(_p, _q, _s); }
function buildDay() {
  const home = G.host, away = G.club; if (!home || !away) return;
  const k = home.id + away.id + G.routeKey + (CREST[home.id] ? 1 : 0) + (CREST[away.id] ? 1 : 0);
  if (k === dayKey && day) return; dayKey = k;
  if (day) { for (const o of day.objs) scene.remove(o); }
  if (fanMesh) fanMesh.count = 0;
  const objs = [], N = built.n, fz = G.finishZ / G.SEG, hw = G.ROADW * M;
  const kick = (() => { const t = G.kick || 72000, h = Math.floor(t / 3600) % 12 || 12, m = Math.floor(t % 3600 / 60); return 'الليلة ' + h + ':' + String(m).padStart(2, '0'); })();
  const st = (G.TH && G.TH.st) || '';
  const fH = flagModel(home, 2.2, 1.35, 6.5), fA = flagModel(away, 2.2, 1.35, 6.5), ptex = posterTex(home, away, st, kick);
  // أعلام على الأعمدة، تكثر كل ما قربت من الملعب
  const LH = [], LA = [];
  for (let i = 30; i < Math.min(N, fz + 25); i++) {
    const near = i > fz - 160, step = near ? 6 : 26; if (i % step) continue;
    for (const side of [-1, 1]) { const f = ((i / step) + (side > 0 ? 1 : 0)) % 2 ? fH : fA; const p = at(i * G.SEG, side * (G.ROADW + 1250));
      (f === fH ? LH : LA).push(mat4(p.x, p.y, p.z, -p.th + (side > 0 ? Math.PI : 0) + Math.PI / 2)); }
  }
  objs.push(...staticInst(fH, LH), ...staticInst(fA, LA));
  // لوحات المباراة
  for (let i = 70; i < Math.min(N, fz - 10); i += 110) { const side = (i / 110 | 0) % 2 ? 1 : -1, o = posterModel(ptex), p = at(i * G.SEG, side * (G.ROADW + 3600));
    o.position.set(p.x, p.y, p.z); o.rotation.y = -p.th + (side > 0 ? -.35 : .35); scene.add(o); objs.push(o); }
  // سيارات المشجعين واقفة على الجنب قبل الملعب، وفوقها أعلام صغيرة
  const cars = ['patrol', 'lx', 'suv'].map(n => models[n]).filter(Boolean);
  const CL = cars.map(() => []), FH = [], FA = [], off = new THREE.Matrix4().compose(new THREE.Vector3(0, 1.7, 1.2), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0)), new THREE.Vector3(1, 1, 1));
  if (cars.length) for (let i = Math.max(5, Math.floor(fz - 70)); i < Math.min(N, fz - 4); i += 6) {
    for (const side of [-1, 1]) { if ((i * 7 + side * 3) % 5 === 0) continue; const ci = (i + (side > 0 ? 1 : 0)) % cars.length, p = at(i * G.SEG + (side > 0 ? 90 : 0), side * (G.ROADW + 1900));
      const m = mat4(p.x, p.y, p.z, -p.th + Math.PI + side * .5); CL[ci].push(m); ((i + side) % 2 ? FH : FA).push(m.clone().multiply(off)); }
  }
  cars.forEach((c, ci) => objs.push(...staticInst(c, CL[ci])));
  objs.push(...staticInst(flagModel(home, .9, .55, 2.4), FH), ...staticInst(flagModel(away, .9, .55, 2.4), FA));
  // الجماهير على الجنبين آخر الطريق: نص لكل نادي
  const FM = fans(900); let n = 0; const ch = new THREE.Color(home.c1), ca = new THREE.Color(away.c1), w = new THREE.Color('#f2f2f2');
  const H2 = lum(home.c1) < .12 ? new THREE.Color(home.c3 || home.c2) : ch, A2 = lum(away.c1) < .12 ? new THREE.Color(away.c3 || away.c2) : ca;
  const fanPos = [];
  for (let i = Math.max(3, Math.floor(fz - 42)); i < Math.min(N, fz + 22); i++) for (const side of [-1, 1]) for (let r = 0; r < 3; r++) for (let q = 0; q < (r ? 1 : 2); q++) {
    if (n >= 900) break; const p = at(i * G.SEG + q * 100, side * (G.ROADW + 1150 + r * 210 + ((i * 13 + r * 7 + q) % 5) * 30));
    fanPos.push([p.x, p.y, p.z, -p.th + (side > 0 ? -Math.PI / 2 : Math.PI / 2), (i * 31 + r * 17 + q * 7) % 97 / 97]);
    FM.setColorAt(n, (side < 0 ? (((i + r + q) % 3) ? H2 : w) : (((i + r + q) % 3) ? A2 : w))); n++;
  }
  FM.count = n; FM.instanceColor.needsUpdate = true;
  // أبراج أنوار الملعب
  day = {objs, fanPos, home, away};
}
function dayFrame(t) {
  if (!day) return; waveU.t.value = t;
  for (const o of day.objs) { if (o.isInstancedMesh) { const c = o.boundingSphere; if (c) { const dx = c.center.x - camPos.x, dz = c.center.z - camPos.z, r = 520 + c.radius; o.visible = dx * dx + dz * dz < r * r; } continue; } const dx = o.position.x - camPos.x, dz = o.position.z - camPos.z; o.visible = dx * dx + dz * dz < 250000; }
  if (fanMesh) { const e = at(G.finishZ, 0), dx = e.x - camPos.x, dz = e.z - camPos.z; fanMesh.visible = dx * dx + dz * dz < 360000; if (!fanMesh.visible) return; }
  const FM = fanMesh; if (FM) { for (let k = 0; k < day.fanPos.length; k++) { const f = day.fanPos[k], j = Math.max(0, Math.sin(t * 7 + f[4] * 40)) * .22; _e.set(0, f[3], 0); _q.setFromEuler(_e); _s.set(1, 1, 1); _p.set(f[0], f[1] + j, f[2]); _m.compose(_p, _q, _s); FM.setMatrixAt(k, _m); } FM.instanceMatrix.needsUpdate = true; }
}
// المرافقة: دراجتين شرطة على جنبي الباص في آخر الطريق
// شرطة الإمارة اللي فيها الملعب: أبوظبي أبيض وأزرق، دبي أبيض وأخضر، الشارقة أبيض وأزرق
function policeColor() { const c = (G.TH && G.TH.city) || ''; return /دبي|حتا/.test(c) ? '#0a6b3a' : /الشارقة|خورفكان|كلباء/.test(c) ? '#123a7a' : /عجمان/.test(c) ? '#1d3f8f' : '#1f5fb4'; }
function policeCar(col) {
  const base = models.patrol; if (!base) return policeBike();
  const g = base.clone(true), stripe = new THREE.Color(col);
  g.traverse(o => { if (!o.isMesh) return; const m = (Array.isArray(o.material) ? o.material[0] : o.material).clone();
    // خط لون الشرطة على جنب السيارة، بس على الصبغ الأبيض (الزجاج والتواير والأنوار على حالها)
    m.onBeforeCompile = sh => { sh.uniforms.uS = {value: stripe}; sh.uniforms.uY = {value: 0}; m.userData.sh = sh;
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;uniform vec3 uS;uniform float uY;').replace('#include <map_fragment>', '#include <map_fragment>\nfloat hy=vW.y-uY;float pw=step(0.62,dot(diffuseColor.rgb,vec3(.333)));float b=step(0.55,hy)*step(hy,0.85)*pw;diffuseColor.rgb=mix(diffuseColor.rgb,uS,b);'); };
    m.customProgramCacheKey = () => 'police'; o.material = m; g.userData.mats = (g.userData.mats || []).concat(m); });
  // حاجز الأنوار فوق السقف
  const bar = new THREE.Group(), bl = new THREE.MeshBasicMaterial({color: 0x2f6bff}), rd = new THREE.MeshBasicMaterial({color: 0xff2a2a});
  bar.add(new THREE.Mesh(new THREE.BoxGeometry(1.3, .12, .3), new THREE.MeshStandardMaterial({color: 0x222222})));
  const L1 = new THREE.Mesh(new THREE.BoxGeometry(.6, .1, .26).translate(-.33, .08, 0), bl), L2 = new THREE.Mesh(new THREE.BoxGeometry(.6, .1, .26).translate(.33, .08, 0), rd); bar.add(L1, L2);
  const s1 = new THREE.Sprite(new THREE.SpriteMaterial({map: glowSpr.map, color: 0x3d7bff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false})), s2 = new THREE.Sprite(new THREE.SpriteMaterial({map: glowSpr.map, color: 0xff3030, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}));
  s1.position.set(-.35, .1, 0); s2.position.set(.35, .1, 0); s1.scale.set(3.2, 3.2, 1); s2.scale.set(3.2, 3.2, 1); bar.add(s1, s2); bar.position.set(0, 1.9, .3); g.add(bar);
  g.userData.fl = [L1, L2, s1, s2]; return g;
}
let escortCol = '';
function escort(bz, t) {
  const col = policeColor();
  if (escortCol !== col) { for (const b of bikes) scene.remove(b); bikes = []; escortCol = col; }
  if (!bikes.length) { for (let i = 0; i < 2; i++) { const b = policeCar(col); b.visible = false; scene.add(b); bikes.push(b); } }
  const on = G.state !== 'menu' && bz > G.finishZ * .62;
  bikes.forEach((b, i) => {
    b.visible = on; if (!on) return; const side = i ? 1 : -1, p = at(bz + (i ? 7 : 16) / MZ, side * (G.ROADW + 520));
    b.position.set(p.x, p.y, p.z); b.rotation.set(0, -p.th + Math.PI, 0); for (const m of b.userData.mats || []) if (m.userData.sh) m.userData.sh.uniforms.uY.value = p.y;
    const ph = Math.floor(t * 6 + i) % 2; b.userData.fl[0].visible = b.userData.fl[2].visible = !!ph; b.userData.fl[1].visible = b.userData.fl[3].visible = !ph;
  });
}
// باص المنافس (الشبح) ثلاثي الأبعاد وشفاف بلون ناديه
function ghost3() {
  const gh = G.ghost;
  if (!gh || !models.coach) { if (ghostObj) ghostObj.visible = false; return; }
  if (!ghostObj) {
    ghostObj = new THREE.Group(); const m = models.coach.clone(true); m.rotation.y = Math.PI; ghostObj.add(m);
    m.traverse(o => { if (o.isMesh) { const gm = new THREE.MeshStandardMaterial({color: 0xffffff, transparent: true, opacity: .38, depthWrite: false, roughness: .4, emissive: 0x000000}); ghostMats.push(gm); o.material = gm; } });
    const lc = document.createElement('canvas'); lc.width = 512; lc.height = 96; ghostLbl = new THREE.Sprite(new THREE.SpriteMaterial({map: new THREE.CanvasTexture(lc), transparent: true, depthWrite: false, fog: false})); ghostLbl.userData.c = lc;
    ghostLbl.scale.set(7, 1.3, 1); ghostLbl.position.set(0, 5.2, 0); ghostObj.add(ghostLbl); scene.add(ghostObj);
  }
  const key = gh.c.id + gh.label;
  if (key !== ghostKey) { ghostKey = key; const c = new THREE.Color(gh.c.c1), e = lum(gh.c.c1) < .12 ? new THREE.Color(gh.c.c3 || '#D7B465') : c; ghostMats.forEach(m => { m.color.copy(e); m.emissive.copy(e).multiplyScalar(.35); });
    const lc = ghostLbl.userData.c, g = lc.getContext('2d'); g.clearRect(0, 0, 512, 96); g.fillStyle = 'rgba(7,18,26,.78)'; g.beginPath(); g.roundRect(6, 10, 500, 76, 38); g.fill(); g.strokeStyle = '#D7B465'; g.lineWidth = 4; g.stroke();
    g.fillStyle = '#F3E3BC'; g.font = '800 40px "Readex Pro", sans-serif'; g.textAlign = 'center'; g.direction = 'rtl'; g.fillText(gh.label, 256, 62); ghostLbl.material.map.needsUpdate = true; }
  const p = at(gh.z, gh.x * G.ROADW); ghostObj.visible = true; ghostObj.position.set(p.x, p.y, p.z); ghostObj.rotation.set(0, -p.th, 0);
}
// أنوار الملعب: أبراج كشافات وأشعة في السما تبين من بعيد
function lights3(e, w, h) {
  if (!masts) {
    masts = new THREE.Group(); const metal = new THREE.MeshStandardMaterial({color: 0x8a9098, metalness: .7, roughness: .35});
    const bc = document.createElement('canvas'); bc.width = 64; bc.height = 256; const b = bc.getContext('2d'); const gr = b.createLinearGradient(0, 256, 0, 0); gr.addColorStop(0, 'rgba(255,244,220,.55)'); gr.addColorStop(1, 'rgba(255,244,220,0)'); b.fillStyle = gr; b.fillRect(0, 0, 64, 256);
    const bh = b.createLinearGradient(0, 0, 64, 0); bh.addColorStop(0, 'rgba(0,0,0,1)'); bh.addColorStop(.5, 'rgba(0,0,0,0)'); bh.addColorStop(1, 'rgba(0,0,0,1)'); b.globalCompositeOperation = 'destination-out'; b.fillStyle = bh; b.fillRect(0, 0, 64, 256);
    const beamM = new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(bc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false});
    for (const sx of [-.48, -.16, .16, .48]) {
      const m = new THREE.Group(); m.add(new THREE.Mesh(new THREE.CylinderGeometry(.5, .9, h * 1.15, 8).translate(0, h * 1.15 / 2, 0), metal));
      const panel = new THREE.Mesh(new THREE.BoxGeometry(12, 6, 1).translate(0, h * 1.15 + 2, 0), new THREE.MeshBasicMaterial({color: 0xfff6e0})); m.add(panel);
      const gl = new THREE.Sprite(glowSpr); gl.scale.set(90, 90, 1); gl.position.set(0, h * 1.15 + 2, 2); m.add(gl);
      const beam = new THREE.Mesh(new THREE.PlaneGeometry(18, 420).translate(0, 210, 0), beamM); beam.position.y = h * 1.15 + 3; beam.userData.beam = 1; m.add(beam);
      m.position.x = sx * w; m.userData.sx = sx; masts.add(m);
    }
    scene.add(masts);
  }
  masts.position.set(e.x, e.y - 2, e.z); masts.rotation.y = -e.th;
  const t = G.clock || 0; masts.children.forEach((m, i) => { const b = m.children.find(o => o.userData.beam); if (b) { b.rotation.z = Math.sin(t * .6 + i * 1.7) * .35 + (m.userData.sx < 0 ? .18 : -.18); b.rotation.y = camYaw + e.th; } });
}

const CAMS = ['chase', 'cab', 'drone'], CAMN = {chase: 'خلف الباص', cab: 'كابينة السواق', drone: 'الدرون'};
R3D.cam = 'chase';   // كاميرا وحدة خلف الباص (الكابينة والدرون انشالوا 16 ديسمبر)
R3D.setCam = c => { R3D.cam = c; try { localStorage.setItem('bus_cam', c); } catch (e) {} const n = document.getElementById('camNm'); if (n) n.textContent = CAMN[c]; };
function camBtn() { const b = document.getElementById('bCam'); if (!b) return; b.hidden = false; R3D.setCam(R3D.cam); b.addEventListener('click', e => { e.stopPropagation(); R3D.setCam(CAMS[(CAMS.indexOf(R3D.cam) + 1) % 3]); }); }
R3D._m = models; R3D._T = THREE;
R3D.info = () => ({v: Math.round((frame3.v || 0) * 3.6), calls: renderer.info.render.calls, tris: renderer.info.render.triangles, pool: poolN, tex: renderer.info.memory.textures, geo: renderer.info.memory.geometries, day: day ? day.objs.filter(o => o.visible).length : 0});
R3D._crew = () => [crewBody && crewBody.count, crewKey, SEATS.length];
R3D.active = () => R3D.on && R3D.ready;
// لو التلفون ثقيل: ننزّل دقة الرسم خطوة خطوة (من غير ما يتغير شكل اللعبة)، ولو بعد أقل دقة بقى بطيء،
// يرجع للعرض العادي بعد ما يخلص السباق (مب في نصه)، والمرة الجاية يبدا عادي على هالتلفون
let perfT = 0, perfN = 0, perfS = 0, pendOff = false;
function perfCheck() {
  const now = performance.now(), st = G.state; if (perfT && st === 'play') { perfS += Math.min(200, now - perfT); perfN++; } perfT = now;
  if (pendOff && st !== 'play' && st !== 'count' && st !== 'pause') { pendOff = false; try { localStorage.setItem('bus_3d_slow', String((+localStorage.getItem('bus_3d_slow') || 0) + 1)); } catch (e) {} gcount('r3d-slow-off'); R3D.off(); return; }
  if (perfN >= 90) { const avg = perfS / perfN; perfS = perfN = 0;
    if (avg > 26 && R3D.pr > 1) { R3D.pr = Math.max(1, +(R3D.pr - .25).toFixed(2)); resize3(); gcount('r3d-pr-' + R3D.pr); }
    else if (avg > 48 && R3D.pr <= 1 && !window.R3D_KEEP) pendOff = true;
    else if (avg < 20) { try { localStorage.removeItem('bus_3d_slow'); } catch (e) {} } }
}
function gcount(n) { try { window.goatcounter && window.goatcounter.count && window.goatcounter.count({path: 'bus-' + n, title: 'bus-' + n, event: true}); } catch (e) {} }
R3D.off = () => { R3D.on = false; for (const id of ['g3d', 'g3bg', 'g3ws']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; } const b = document.getElementById('bCam'); if (b) b.hidden = true; };
let errN = 0;
R3D.frame = () => { perfCheck(); try { frame3(); errN = 0; } catch (err) { if (++errN < 5) { console.error(err); return; } console.error(err); R3D.failed = true; gcount('r3d-error-' + String(err && err.message || err).replace(/[^a-zA-Z0-9]+/g, '-').slice(0, 60)); R3D.off(); } };
R3D.canvas = () => glc;
R3D.layers = () => [bgc, glc, wsc, document.getElementById('game')];
R3D.init = async () => {
  try {
    const t = document.createElement('canvas').getContext('webgl2'); if (!t) throw new Error('no webgl2');
    let slow = 0; try { slow = +localStorage.getItem('bus_3d_slow') || 0; } catch (e) {} if (slow >= 2 && !/[?&]3d\b/.test(location.search)) { gcount('r3d-skip-slow'); throw new Error('slow device'); }
    make(); await loadModels(); R3D.ready = true; R3D.on = true; R3D.wet = true;
  } catch (e) { R3D.failed = true; console.warn('3D off:', e); }
};
R3D.init();
