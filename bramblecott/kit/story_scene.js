// ##################################################################################################
// #  SCENE   Bramblecott story engine: every shot, cast, camera and caption comes from SPEC.        #
// #  Built on the /roblox STYLE KIT above (claude-animation-skills, MIT). Original characters only. #
// ##################################################################################################
const stage = makeStage({ shadow: [-18, 18, 22, -26] }), { scene, camera } = stage;
const NIGHT_SKY = '#22345f';

// ---------- sets: all built once at the origin; only the current shot's set is visible
function streetLamp(g, x, z) { add(g, tube(.16, 7, { top: .12 }), '#3a3f4a', x, 3.5, z); add(g, ball(.55), glowing('#ffd88a', 2.2), x, 7.2, z).castShadow = false; }
function moonWindow(g, x, y, z, yaw) { PROPS.poster(g, x, y, z, yaw, (c, w, h) => { const s = c.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#1b2a55'); s.addColorStop(1, '#3d5a9a'); c.fillStyle = s; c.fillRect(0, 0, w, h); c.fillStyle = '#fff6d0'; c.beginPath(); c.arc(w * .68, h * .3, 34, 0, TAU); c.fill(); c.fillStyle = '#ffffff'; for (let i = 0; i < 18; i++) { c.globalAlpha = .7; c.fillRect((i * 53) % w, (i * 97) % (h * .7), 3, 3); } c.globalAlpha = 1; c.strokeStyle = '#ffffff'; c.lineWidth = 10; c.strokeRect(0, 0, w, h); c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w / 2, h); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.stroke(); }, 4, 4.6); }
const BUILD = {
  classroom: (g) => {
    makeRoom(g, { back: -18, lamps: 2 });
    chalkboard(g, -3.7, 8.2, -17.8, 11, 4.7, (c, w, h) => { chalk(c, 'TOWN', w * .5, h * .12, h * .3, '#ffffff', 3); chalk(c, 'RULES', w * .5, h * .58, h * .3, '#ffe27a', 4); });
    PROPS.clock(g, 5.1, 10.3, -17.8, 3, 15); PROPS.door(g, 6.7, -17.9);
    for (const z of [-13.5, -7, -.5]) PROPS.window(g, -9.85, 6.6, z, 90);
    PROPS.shelf(g, 9.1, -11, -90, 6);
    for (const [x, z] of [[-4.6, -12], [0, -12], [4.6, -12], [-4.6, -6], [4.6, -6]]) PROPS.desk(g, x, z, 0, { paper: x > 0 });
  },
  bedroom: (g) => {
    makeRoom(g, { w: 16, d: 26, back: -12, wall: '#7f93cf', ceiling: '#6a7bb6', lamps: 0, floor: '#9a7458' });
    add(g, block(5.2, 1.4, 8.4, { r: .2 }), '#e9e3f4', -4.6, .7, -7.5); add(g, block(5.4, 3.2, .5, { r: .15 }), '#7a4a2e', -4.6, 1.6, -11.6); add(g, block(4.6, .9, 5.2, { r: .3 }), '#ff8fb0', -4.6, 1.75, -6.2); add(g, block(2.6, .7, 1.6, { r: .3 }), '#ffffff', -4.6, 1.9, -10.2);
    moonWindow(g, 3, 6.4, -11.8, 0);
    add(g, block(1.8, 2.2, 1.8, { r: .1 }), '#7a4a2e', 1.3, 1.1, -10.6); add(g, ball(.55), glowing('#ffcf7a', 2.6), 1.3, 3, -10.6).castShadow = false;
    PROPS.door(g, 7.9, -4); PROPS.backpack(g, 4.6, -9.5, '#2aa7a0'); PROPS.books(g, 1.0, 2.2, -10.4, 20);
  },
  street: (g) => {
    makeStreet(g);
    const cols = [['#f4c95d', '#8c3b3b'], ['#9ad0e8', '#3b4f8c'], ['#f2a7a0', '#6b3b5c'], ['#b9e0a5', '#5c4a3b'], ['#f7e3b0', '#3b6b5c']];
    [-26, -12, 2, 16].forEach((z, i) => { PROPS.house(g, -15, z, 90, ...cols[i % 5]); PROPS.house(g, 15, z + 6, -90, ...cols[(i + 2) % 5]); });
    for (const z of [-30, -18, -6, 6]) { streetLamp(g, -7.2, z); streetLamp(g, 7.2, z + 6); }
    for (const z of [-40, -34]) for (const x of [-22, -9, 9, 22]) PROPS.tree(g, x + (z % 3), z, 1.3);
  },
  forest: (g) => {
    add(g, block(200, 1, 200, { r: .02, shade: 0 }), '#4f9a43', 0, -.5, 0).castShadow = false;
    add(g, block(4, .1, 80, { r: .02, shade: 0 }), '#a68a62', 0, .02, -20).castShadow = false;
    const r = rng(11); for (let i = 0; i < 70; i++) { const x = (r() - .5) * 70, z = -6 - r() * 60; if (Math.abs(x) < 3.5) continue; PROPS.tree(g, x, z, 1 + r() * 1.1, r() > .5 ? '#2f7a3a' : '#3d8f45'); }
    for (const x of [-18, -12, 12, 18]) PROPS.tree(g, x, 4 + Math.abs(x) * .2, 1.4, '#2f7a3a');
  },
  lake: (g) => {
    add(g, block(200, 1, 200, { r: .02, shade: 0 }), '#5aaa4b', 0, -.5, 0).castShadow = false;
    const water = new THREE.Mesh(new THREE.CircleGeometry(16, 48), new THREE.MeshStandardMaterial({ color: '#2f6fb8', roughness: .15, metalness: .1, emissive: '#16376a', emissiveIntensity: .35 })); water.rotation.x = -Math.PI / 2; water.position.set(0, .03, -18); water.receiveShadow = true; g.add(water);
    add(g, block(3.2, .4, 10, { r: .1 }), '#a0703f', 0, .25, -4);
    const r = rng(5); for (let i = 0; i < 26; i++) { const a = r() * TAU, d = 19 + r() * 9; PROPS.tree(g, Math.cos(a) * d, -18 + Math.sin(a) * d * .7, 1 + r() * .6, '#2f7a3a'); }
    for (const z of [-2, 4]) streetLamp(g, -3, z);
  },
};
const SETS = {}; for (const name of new Set(SPEC.shots.map((s) => s.set))) { const g = group(scene); (BUILD[name] || BUILD.street)(g); g.visible = false; SETS[name] = g; }

// ---------- people
const KIDS = {}; for (const [id, s] of Object.entries(SPEC.chars)) { const K = makeKid(s); if (s.scale) K.root.scale.setScalar(s.scale); scene.add(K.root); K.root.visible = false; KIDS[id] = K; }
const NO_BLINK = new Set(['blink', 'shock', 'scared', 'yell', 'yell2', 'dizzy', 'happy', 'wince']);
function actPose(act, t, seed) {
  switch (act) {
    case 'walk': return mix(POSES.stand(t, seed), POSES.run(t * 8 + seed), .5);
    case 'run': return POSES.run(t * 14 + seed);
    case 'talk': { const p = POSES.stand(t, seed); p.face = Math.sin(t * 17 + seed) > 0 ? 'grin' : 'smile'; p.armR = [28 + 14 * Math.sin(t * 4 + seed), 12, 46]; p.head = [0, 6 * Math.sin(t * 2 + seed), 3 * Math.sin(t * 5)]; return p; }
    case 'laugh': { const p = POSES.cheer(t, seed); p.armL = [40, 20, 70]; p.armR = [40, 20, 70]; p.face = Math.sin(t * 20 + seed) > 0 ? 'happy' : 'grin'; p.lean = -6 + 3 * Math.sin(t * 20); return p; }
    case 'scared': return { ...POSES.stand(t, seed), armL: [60, 20, 100], armR: [60, 20, 100], lean: -6, face: 'scared', sq: .97 };
    case 'sneak': return { ...mix(POSES.crouch(), POSES.run(t * 5 + seed), .35), face: 'sideeye' };
    case 'sleep': return { ...POSES.sit(t, seed), face: 'blink', head: [12, 0, 18], armL: [10, 6, 10], armR: [10, 6, 10] };
    case 'sleepwalk': { const p = mix(POSES.stand(t, seed), POSES.run(t * 5 + seed), .3); p.armL = [88, 4, 4]; p.armR = [88, 4, 4]; p.head = [10, 0, 8 * Math.sin(t * 1.5 + seed)]; p.face = 'blink'; return p; }
    case 'wave': { const p = POSES.stand(t, seed); p.armR = [150, 30 + 25 * Math.sin(t * 9 + seed), 20]; p.face = 'happy'; return p; }
    case 'sad': return { ...POSES.stand(t * .4, seed), head: [18, 0, 0], armL: [-4, 4, 4], armR: [-4, 4, 4], lean: 6, face: 'worry' };
    case 'angry': { const p = POSES.stand(t, seed); p.armL = [20, 30, 110]; p.armR = [20, 30, 110]; p.lean = 4 + 2 * Math.sin(t * 8); p.face = 'sideeye'; return p; }
    case 'crouch': case 'land': case 'shrug': return POSES[act]();
    case 'hop': case 'leap': return POSES[act]((t * 1.1 + seed) % 1);
    default: return (POSES[act] || POSES.stand)(t, seed);
  }
}

// ---------- camera: named framings relative to the first cast member, or explicit keys
function frame(type, x, z) {
  switch (type) {
    case 'wide': return { from: [x + 4, 7.5, z + 19], to: [x + 1.5, 6.5, z + 16], look: [x, 3.6, z] };
    case 'low': return { from: [x - 1.4, 2.1, z + 11], to: [x - .4, 2.4, z + 9.6], look: [x, 4.7, z] };
    case 'face': return { from: [x + .6, 4.9, z + 8.2], to: [x + .3, 4.8, z + 7.0], look: [x, 4.5, z] };
    case 'over': return { from: [x + 3.4, 5.4, z + 6.5], to: [x + 2.6, 5.2, z + 5.4], look: [x - 1.5, 4.4, z - 2] };
    case 'top': return { from: [x + .5, 17, z + 9], to: [x + .3, 14, z + 7], look: [x, 1, z] };
    case 'two': return { from: [x + 1.6, 4.4, z + 13.5], to: [x + .6, 4.5, z + 11.5], look: [x, 3.9, z] };
    case 'push': return { from: [x + .4, 4.2, z + 11], to: [x + .2, 4.4, z + 5.6], look: [x, 4.2, z] };
    default: return { from: [x + 1.4, 3.5, z + 9.5], to: [x + .5, 3.7, z + 7.6], look: [x, 4.3, z] };    // close, slightly low
  }
}

// ---------- captions: 2-3 words per card, spoken word highlighted, bottom third, clear of faces
const NS = 'http://www.w3.org/2000/svg';   // svg (the caption layer) comes from the kit
const CAP_Y = SPEC.capY || 1232, CAP_SIZE = SPEC.capSize || 88, HI = SPEC.highlight || '#ffb84d';
const flash = document.createElementNS(NS, 'rect'); flash.setAttribute('width', 1080); flash.setAttribute('height', 1920); flash.setAttribute('fill', '#ffffff'); flash.style.opacity = 0; svg.append(flash);
const chunks = []; { let cur = []; SPEC.words.forEach((w, i) => { cur.push(i); const end = /[.,!?;:]['"’”]*$/.test(w.w) || cur.length === 3 || cur.map((j) => SPEC.words[j].w).join(' ').length > 11; if (end) { chunks.push(cur); cur = []; } }); if (cur.length) chunks.push(cur); }
const capEls = chunks.map((idx) => { const mk = (shadow) => { const el = document.createElementNS(NS, 'text'); el.style.fontSize = CAP_SIZE + 'px'; el.style.strokeWidth = CAP_SIZE * .14 + 'px'; el.style.letterSpacing = '.02em'; idx.forEach((j, k) => { const sp = document.createElementNS(NS, 'tspan'); sp.textContent = (k ? ' ' : '') + SPEC.words[j].w.replace(/[".,!?;:]/g, '').replace(/^'|'$/g, '').toUpperCase(); el.append(sp); }); if (shadow) { el.style.fill = el.style.stroke = 'rgba(10,8,16,.45)'; } svg.append(el); return el; }; return { idx, sh: mk(true), el: mk(false) }; });
function drawCaptions(t) {
  let on = -1; chunks.forEach((idx, c) => { const s = SPEC.words[idx[0]].s, nx = c + 1 < chunks.length ? SPEC.words[chunks[c + 1][0]].s : SPEC.words[idx[idx.length - 1]].e + .4; if (t >= s - .02 && t < nx) on = c; });
  capEls.forEach(({ idx, sh, el }, c) => {
    const vis = c === on; sh.style.display = el.style.display = vis ? '' : 'none'; if (!vis) return;
    const C = capEls[c]; if (C.fit === undefined) { const len = el.getComputedTextLength ? el.getComputedTextLength() : 0; C.fit = len > 940 ? 940 / len : 1; }
    const a = t - SPEC.words[idx[0]].s, sc = C.fit * (1 + .12 * Math.exp(-Math.max(0, a) * 18));
    let act = 0; idx.forEach((j, k) => { if (t >= SPEC.words[j].s - .03) act = k; });
    [...el.children].forEach((sp, k) => { sp.style.fill = k === act ? HI : '#ffffff'; });
    for (const [e, o] of [[sh, CAP_SIZE * .07], [el, 0]]) e.setAttribute('transform', `translate(540 ${(CAP_Y + o).toFixed(1)}) scale(${sc.toFixed(3)}) translate(0 ${(CAP_SIZE * .35).toFixed(1)})`);
  });
}
// the rule label at the top of the first beat
const lab = SPEC.label ? (() => { const g = document.createElementNS(NS, 'g'), r = document.createElementNS(NS, 'rect'), tx = document.createElementNS(NS, 'text'); tx.textContent = SPEC.label.text; tx.style.fontSize = '64px'; tx.style.strokeWidth = '0'; tx.style.fill = '#ffffff'; const w = 64 * .72 * SPEC.label.text.length + 70; r.setAttribute('x', -w / 2); r.setAttribute('y', -52); r.setAttribute('width', w); r.setAttribute('height', 104); r.setAttribute('rx', 22); r.setAttribute('fill', SPEC.label.color || '#b3261e'); r.setAttribute('stroke', '#ffffff'); r.setAttribute('stroke-width', 6); tx.setAttribute('y', 23); g.append(r, tx); svg.append(g); return g; })() : null;
function drawLabel(t) { if (!lab) return; const a = t - SPEC.label.t0, on = a >= 0 && t < SPEC.label.t1; lab.style.display = on ? '' : 'none'; if (on) lab.setAttribute('transform', `translate(540 330) scale(${(.4 + .6 * back(a / .3)).toFixed(3)})`); }

// ---------- one frame
function shotAt(t) { let s = SPEC.shots[0]; for (const x of SPEC.shots) if (t >= x.t0) s = x; return s; }
const v3 = (a) => new THREE.Vector3(...a);
function renderAt(t) {
  const sh = shotAt(t), a = t - sh.t0, d = Math.max(.2, sh.t1 - sh.t0), k = clamp(a / d), ease = k * k * (3 - 2 * k);
  for (const [n, g] of Object.entries(SETS)) g.visible = n === sh.set;
  const night = sh.night ?? (sh.set === 'bedroom');
  scene.background.set(night ? NIGHT_SKY : '#bfe3ff'); stage.sun.intensity = night ? 1.05 : 1.85; stage.sun.color.set(night ? '#cfe0ff' : '#fff2dc'); stage.hemi.intensity = night ? .95 : 1.3;
  for (const K of Object.values(KIDS)) K.root.visible = false;
  let fx0 = 0, fz0 = 0;
  (sh.cast || []).forEach((c, i) => {
    const K = KIDS[c.id]; if (!K) return; K.root.visible = true;
    const seed = i * 1.7 + 0.3, mk = c.to ? smooth(c.moveFrom || 0, c.moveTo || 1, k) : 0;
    const x = lerp(c.x || 0, c.to ? c.to[0] : c.x || 0, mk), z = lerp(c.z || 0, c.to ? c.to[1] : c.z || 0, mk);
    if (i === 0 || (sh.cam === 'two' && i === 1)) { const cx = c.to ? c.to[0] * .5 + (c.x || 0) * .5 : c.x || 0, cz = c.to ? c.to[1] * .5 + (c.z || 0) * .5 : c.z || 0; if (i === 0) { fx0 = cx; fz0 = cz; } else { fx0 = (fx0 + cx) / 2; fz0 = (fz0 + cz) / 2; } }
    const moving = c.to && mk > 0 && mk < 1;
    const yaw = c.yaw ?? (c.to ? Math.atan2(c.to[0] - (c.x || 0), c.to[1] - (c.z || 0)) / D : 0);
    const act = moving ? (c.act === 'run' ? 'run' : c.act === 'sneak' ? 'sneak' : 'walk') : (c.end && c.to ? c.end : c.act || 'stand');
    const p = actPose(act, c.freeze ? 0 : t, seed);
    let face = c.face || p.face || 'smile'; if (k > (c.faceAt ?? 2) && c.face2) face = c.face2;
    if (!c.freeze && !NO_BLINK.has(face) && ((t + seed * 1.3) % 3.4) < .13) face = 'blink';
    pose(K, { ...p, x, y: c.y || 0, z, yaw, face, ...(c.air ? { air: true } : {}) });
  });
  const cam = typeof sh.cam === 'object' && sh.cam ? sh.cam : frame(sh.cam, sh.fx_x ?? fx0, sh.fx_z ?? fz0);
  const P = v3(cam.from).lerp(v3(cam.to || cam.from), ease), L = v3(cam.look).lerp(v3(cam.lookTo || cam.look), ease);
  if (sh.fx === 'shake' || sh.fx === 'boom') { const w = wobble(a, 28, 5) * .35; P.x += w; P.y += w * .6; }
  camera.position.copy(P); camera.lookAt(L); camera.fov = (sh.fov || 52) / (1 + .07 * Math.exp(-a * 10)); camera.updateProjectionMatrix();
  stage.render();
  flash.style.opacity = (sh.fx === 'boom' || sh.fx === 'flash') ? (.55 * Math.exp(-a * 12)).toFixed(3) : 0;
  drawCaptions(t); drawLabel(t);
}
