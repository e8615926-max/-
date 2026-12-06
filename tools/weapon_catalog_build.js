// Weapon catalog renderer: game weapons via buildWeapon + standalone models for gear the game lacks.
window.__wchart = function () {
  const A = __arena, V3 = THREE.Vector3, V2 = THREE.Vector2, TAU = Math.PI * 2;
  const ONLY = window.__wonly || null;
  // ---------- materials ----------
  const M = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: .6 }, o));
  const grainTex = (base, dark, key) => { const c = document.createElement('canvas'); c.width = 64; c.height = 512; const x = c.getContext('2d'); x.fillStyle = base; x.fillRect(0, 0, 64, 512);
    for (let i = 0; i < 70; i++) { x.strokeStyle = `rgba(${dark},${.08 + Math.random() * .22})`; x.lineWidth = .5 + Math.random() * 2; const px = Math.random() * 64; x.beginPath(); x.moveTo(px, 0); for (let y = 0; y <= 512; y += 32) x.lineTo(px + Math.sin(y * .02 + i) * 2.5, y); x.stroke(); }
    for (let i = 0; i < 6; i++) { x.fillStyle = `rgba(${dark},.35)`; x.beginPath(); x.ellipse(Math.random() * 64, Math.random() * 512, 2, 9, 0, 0, TAU); x.fill(); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.encoding = THREE.sRGBEncoding; t.anisotropy = 4; return t; };
  const woodM = (base, dark = '40,22,10', rough = .62) => M(0xffffff, { map: grainTex(base, dark), roughness: rough });
  const wood = woodM('#5e3a1e'), woodL = woodM('#8a6236', '60,34,14'), woodD = woodM('#2e1c10', '10,6,3', .5), lacq = woodM('#1a0f0a', '0,0,0', .28), lacqR = woodM('#6a1410', '30,4,2', .3), bamboo = woodM('#b89a5a', '90,66,30', .5);
  const st = A.steelMat(0x70747c, .3), stD = A.steelMat(0x3a3d42, .36), bl = A.bladeSteel(), iron = M(0x2a2a2e, { metalness: .8, roughness: .45 }), ironR = M(0x3a3430, { metalness: .6, roughness: .62 });
  const brass = M(0xc8a052, { metalness: .85, roughness: .28 }), bronze = M(0xa8763a, { metalness: .8, roughness: .35 }), gold = M(0xd8b060, { metalness: .9, roughness: .22 });
  const lea = M(0x3a2414, { roughness: .78 }), leaR = M(0x5a2a14, { roughness: .7 }), cord = M(0xb89a6a, { roughness: .9 }), silk = M(0x1a2440, { roughness: .82 }), silkB = M(0x14110e, { roughness: .85 }), same = M(0xe8e2d0, { roughness: .7 });
  const red = M(0x9a1a14, { roughness: .9 }), feath = M(0xece4d4, { roughness: .9, side: THREE.DoubleSide }), featB = M(0x2a2420, { roughness: .9, side: THREE.DoubleSide });
  let mailM = null; { const g = new THREE.Group(); A.buildCatalogHelmet('hk25', g); g.traverse(o => { if (o.material && o.material.userData && o.material.userData.uid === 'mail') mailM = o.material; }); mailM = mailM.clone(); mailM.map = mailM.map.clone(); mailM.map.needsUpdate = true; mailM.map.repeat.set(10, 10); mailM.bumpMap = mailM.map; mailM.metalness = .7; mailM.roughness = .42; mailM.color.set(0x5a5d63); }
  // ---------- geometry helpers (axis = +y, grip near origin) ----------
  const add = (g, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); g.add(m); return m; };
  const cyl = (g, r0, r1, h, mat, y = 0, seg = 24, x = 0, z = 0) => add(g, new THREE.CylinderGeometry(r1, r0, h, seg), mat, x, y + h / 2, z);
  const lathe = (g, pts, mat, y = 0, seg = 32) => add(g, new THREE.LatheGeometry(pts.map(p => new V2(p[0], p[1])), seg), mat, 0, y);
  const ext = (g, pts, th, mat, bev = .002, x = 0, y = 0, z = 0) => { const s = new THREE.Shape(); pts.forEach((q, i) => i ? s.lineTo(q[0], q[1]) : s.moveTo(q[0], q[1])); const geo = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev, bevelSegments: 2, curveSegments: 16 }); geo.translate(0, 0, -th / 2); return add(g, geo, mat, x, y, z); };
  const tube = (g, pts, r, mat, closed = false, seg) => add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q => new V3(q[0], q[1], q[2] || 0)), closed), seg || Math.max(24, pts.length * 12), r, 10, closed), mat);
  const sph = (g, r, mat, x, y, z = 0, sc) => { const m = add(g, new THREE.SphereGeometry(r, 16, 12), mat, x, y, z); if (sc) m.scale.set(...sc); return m; };
  const ring = (g, r, t, mat, y, x = 0, z = 0) => { const m = add(g, new THREE.TorusGeometry(r, t, 8, 32), mat, x, y, z); m.rotation.x = Math.PI / 2; return m; };
  const wrapGrip = (g, y0, y1, r, mat = silk, under = same) => { cyl(g, r * .96, r * .96, y1 - y0, under, y0, 20); const turns = (y1 - y0) / .028;
    for (const sg of [1, -1]) { const pts = []; const n = Math.ceil(turns * 10); for (let i = 0; i <= n; i++) { const t = i / n, a = sg * t * turns * TAU / 2; pts.push([Math.cos(a) * r, y0 + t * (y1 - y0), Math.sin(a) * r]); } tube(g, pts, r * .26, mat, false, n); } };
  const chain = (g, pts, rr = .011, mat = iron) => { const c = new THREE.CatmullRomCurve3(pts.map(q => new V3(q[0], q[1], q[2] || 0))), L = c.getLength(), n = Math.max(2, Math.round(L / (rr * 3.3))), Y = new V3(0, 1, 0);
    for (let i = 0; i < n; i++) { const t = (i + .5) / n, q = c.getPointAt(t), tg = c.getTangentAt(t); const l = add(g, new THREE.TorusGeometry(rr * 1.2, rr * .38, 6, 14), mat, q.x, q.y, q.z); l.scale.set(1, 1.6, 1); l.quaternion.setFromUnitVectors(Y, tg); l.rotateY(i % 2 ? Math.PI / 2 : 0); } };
  const arc = (cx, cy, r, a0, a1, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; });
  const fuller = (g, w, y0, y1, th, x = 0) => { for (const sd of [-1, 1]) { const f = add(g, new THREE.BoxGeometry(w, y1 - y0, .001), stD, x, (y0 + y1) / 2, sd * (th / 2 + .0016)); } };
  const spearHead = (g, len, w, y, mat = bl, th = .012) => { const pts = [[0, len], [w * .55, len * .55], [w / 2, len * .3], [w * .12, 0], [-w * .12, 0], [-w / 2, len * .3], [-w * .55, len * .55]]; ext(g, pts, th, mat, .003, 0, y); };
  // ---------- custom builders ----------
  const B = {};
  B.kote = (spikes) => { const g = new THREE.Group(), L = .42;
    lathe(g, [[.034, 0], [.046, .05], [.056, .25], [.06, L], [.055, L + .02]], silk, 0); // sleeve
    const mb = add(g, new THREE.CylinderGeometry(.06, .05, L - .06, 28, 1, true), mailM, 0, .03 + (L - .06) / 2); mb.scale.setScalar(1.01);
    for (let k = 0; k < 4; k++) { const y = .07 + k * .085, r = .05 + k * .003; const pl = add(g, new THREE.CylinderGeometry(r + .006, r + .004, .07, 28, 1, true, -1.15, 2.3), M(0x2a2a2e, { metalness: .8, roughness: .35, side: THREE.DoubleSide }), 0, y + .035); for (const a of [-.9, .9]) { const q = sph(g, .006, brass, Math.sin(a) * (r + .008), y + .035, Math.cos(a) * (r + .008)); } }
    const tek = ext(g, [[-.05, 0], [.05, 0], [.06, -.08], [0, -.12], [-.06, -.08]], .008, M(0x2a2a2e, { metalness: .8, roughness: .35 }), .003, 0, 0, .04); tek.rotation.x = -.25;
    for (const y of [.06, .36]) { const t = ring(g, .062, .006, lea, y); }
    if (spikes) for (let k = 0; k < 4; k++) for (const a of [-.5, 0, .5]) { const r = .056 + k * .003, s = add(g, new THREE.ConeGeometry(.009, .05, 10), st, Math.sin(a) * (r + .03), .1 + k * .085, Math.cos(a) * (r + .03)); s.lookAt(Math.sin(a) * 2, .1 + k * .085, Math.cos(a) * 2); s.rotateX(Math.PI / 2); }
    return g; };
  B.taokien = () => { const g = new THREE.Group(); wrapGrip(g, 0, .17, .015, silkB, lea); lathe(g, [[0, 0], [.02, .005], [.024, .02], [.018, .035], [0, .04]], brass, -.035);
    ext(g, [[-.06, 0], [.06, 0], [.045, .025], [.02, .03], [-.02, .03], [-.045, .025]], .03, brass, .003, 0, .17);
    ext(g, [[-.018, 0], [.018, 0], [.016, .55], [0, .62], [-.016, .55]], .006, bl, .002, 0, .2); add(g, new THREE.BoxGeometry(.0015, .55, .009), st, 0, .48, 0);
    tube(g, [[0, -.035], [.03, -.08], [.02, -.14], [.05, -.2]], .006, red); return g; };
  B.dalwel = () => { const g = new THREE.Group(); wrapGrip(g, 0, .14, .016, lea, leaR); sph(g, .026, brass, 0, -.015);
    cyl(g, .012, .012, .24, brass, .14, 12).rotation.z = Math.PI / 2; const cg = g.children[g.children.length - 1]; cg.position.set(-.12, .15, 0); cg.position.x = 0; cg.rotation.z = Math.PI / 2; cg.position.y = .15;
    for (const sd of [-1, 1]) sph(g, .016, brass, sd * .12, .15);
    ext(g, [[-.026, 0], [.026, 0], [.022, .6], [0, .68], [-.022, .6]], .007, bl, .002, 0, .16); fuller(g, .012, .2, .58, .007); return g; };
  B.khandar = () => { const g = new THREE.Group(); lathe(g, [[0, 0], [.045, .005], [.05, .015], [.02, .02], [.016, .04], [.02, .12], [.03, .13], [0, .135]], brass, -.02);
    add(g, new THREE.ConeGeometry(.008, .07, 10), brass, 0, -.05).rotation.x = Math.PI; const kb = tube(g, [[-.05, .12], [-.08, .05], [-.06, -.01], [-.03, -.015]], .006, brass);
    ext(g, [[-.06, 0], [.06, 0], [.03, .03], [-.03, .03]], .02, brass, .003, 0, .12); ext(g, [[-.026, 0], [.026, 0], [.034, .55], [.03, .64], [0, .68], [-.03, .64], [-.034, .55]], .006, bl, .002, 0, .15);
    for (const y of [.18, .36]) { ext(g, [[-.02, 0], [.02, 0], [0, .06]], .0075, brass, .001, 0, y); } return g; };
  B.kora = () => { const g = new THREE.Group(); lathe(g, [[0, 0], [.032, .005], [.03, .02], [.018, .04], [.016, .12], [.03, .135], [0, .14]], brass, -.02); wrapGrip(g, .0, .1, .015, lea, leaR);
    const pts = []; for (let i = 0; i <= 20; i++) { const t = i / 20; pts.push([.012 + t * t * .07 + Math.sin(t * 3) * .01, t * .56]); } const top = arc(-.02, .56, .1, 0, Math.PI * .85, 10).map(q => [q[0], q[1] - .04]); const back = []; for (let i = 20; i >= 0; i--) { const t = i / 20; back.push([-.012 - t * t * .02 + t * .03, t * .52]); }
    ext(g, [...pts, ...top, ...back], .007, bl, .002, 0, .14); ext(g, [[-.008, 0], [.008, 0], [.004, .02], [0, .01], [-.004, .02]], .0072, stD, 0, -.004, .16); return g; };
  B.kozuka = () => { const g = new THREE.Group(); ext(g, [[-.01, 0], [.01, 0], [.01, .1], [-.01, .1]], .007, gold, .002); for (let k = 0; k < 6; k++) { add(g, new THREE.TorusGeometry(.004, .0015, 6, 12), brass, (k % 2 ? .003 : -.003), .012 + k * .015, .0045); }
    ext(g, [[-.006, 0], [.007, 0], [.004, .12], [-.006, .1]], .003, bl, .001, 0, .1); return g; };
  B.shikomi = () => { const g = new THREE.Group(); cyl(g, .016, .017, .72, woodD, 0); cyl(g, .018, .018, .012, brass, .72); cyl(g, .0175, .0175, .012, brass, .0);
    cyl(g, .016, .016, .2, woodD, .82); add(g, new THREE.SphereGeometry(.017, 16, 8, 0, TAU, 0, Math.PI / 2), woodD, 0, 1.02); cyl(g, .018, .018, .01, brass, .812);
    ext(g, [[-.011, 0], [.011, 0], [.011, .08], [-.011, .09]], .004, bl, .001, 0, .73); return g; };
  B.nekode = () => { const g = new THREE.Group(); const st2 = add(g, new THREE.TorusGeometry(.05, .012, 8, 30, Math.PI * 1.6), lea, 0, 0); st2.scale.set(1.2, .5, 1); 
    for (let k = 0; k < 4; k++) { const aa = Math.PI * (.78 - .56 * k / 3), x = Math.cos(aa) * .06, y = Math.sin(aa) * .025 + .006; const r = add(g, new THREE.TorusGeometry(.011, .003, 6, 16), iron, x, y); r.rotation.x = Math.PI / 2;
      ext(g, [[-.004, 0], [.004, 0], [.006, .02], [.002, .045], [-.008, .06], [-.002, .035], [-.006, .015]], .003, st, .001, x, y + .005, .006); } return g; };
  B.tonfa = () => { const g = new THREE.Group(); lathe(g, [[0, -.02], [.018, -.015], [.021, 0], [.021, .5], [.018, .51], [0, .515]], woodL); cyl(g, .013, .014, .12, woodL, 0, 16, 0, 0).rotation.x = Math.PI / 2; const h = g.children[g.children.length - 1]; h.position.set(0, .12, .07); sph(g, .017, woodL, 0, .12, .135); return g; };
  B.nunchaku = () => { const g = new THREE.Group(); const s1 = add(g, new THREE.CylinderGeometry(.015, .018, .3, 8), woodD, -.08, .15); s1.rotation.z = .25; const s2 = add(g, new THREE.CylinderGeometry(.015, .018, .3, 8), woodD, .08, .15); s2.rotation.z = -.25;
    for (const s of [s1, s2]) { for (const y of [-.12, .12]) { const r = add(g, new THREE.CylinderGeometry(.0185, .0185, .008, 8), brass, 0, 0); r.position.copy(s.position).add(new V3(0, y, 0).applyEuler(s.rotation)); r.rotation.copy(s.rotation); } }
    const e1 = new V3(0, .15, 0).applyEuler(s1.rotation).add(s1.position), e2 = new V3(0, .15, 0).applyEuler(s2.rotation).add(s2.position);
    chain(g, [[e1.x, e1.y + .01], [-.01, e1.y + .07], [.01, e2.y + .07], [e2.x, e2.y + .01]], .007); return g; };
  B.chakram = () => { const g = new THREE.Group(); const r = add(g, new THREE.LatheGeometry([[.12, 0], [.15, .004], [.18, 0], [.15, -.004], [.12, 0]].map(q => new V2(q[0], q[1])), 64), bl); r.rotation.x = Math.PI / 2;
    const r2 = add(g, new THREE.TorusGeometry(.135, .0025, 6, 64), brass); for (let k = 0; k < 16; k++) { const a = k / 16 * TAU; add(g, new THREE.SphereGeometry(.004, 8, 6), gold, Math.cos(a) * .15, Math.sin(a) * .15, .004); } return g; };
  B.chain = () => { const g = new THREE.Group(); const pts = []; for (let i = 0; i <= 12; i++) { const t = i / 12; pts.push([Math.sin(t * Math.PI * 2) * .12, t * .9, Math.cos(t * 5) * .02]); } chain(g, pts, .014);
    for (const [x, y] of [[pts[0][0], -.04], [pts[12][0], .94]]) { const w = lathe(g, [[0, -.03], [.025, -.025], [.03, 0], [.025, .025], [0, .03]], iron, 0); w.position.set(x, y, 0); } return g; };
  B.fukumi = () => { const g = new THREE.Group(); for (let k = 0; k < 4; k++) { const n = lathe(g, [[0, 0], [.0025, .01], [.002, .07], [0, .085]], st, 0, 10); n.position.set(-.03 + k * .02, k * .005, 0); n.rotation.z = (k - 1.5) * .12; } const t = add(g, new THREE.TorusGeometry(.012, .002, 6, 14), brass, 0, .0); return g; };
  B.lajintang = () => { const g = new THREE.Group(); cyl(g, .016, .016, 1.6, wood, 0); for (const y of [.02, 1.56]) cyl(g, .019, .019, .03, bronze, y);
    const cr = [...arc(0, 1.7, .14, Math.PI * .05, Math.PI * .95, 20), ...arc(0, 1.67, .1, Math.PI * .9, Math.PI * .1, 20).reverse().reverse()]; const outer = arc(0, 1.6, .16, Math.PI * .1, Math.PI * .9, 20), inner = arc(0, 1.62, .1, Math.PI * .85, Math.PI * .15, 20);
    ext(g, [...outer, ...inner], .008, bl, .002, 0, .02); cyl(g, .02, .016, .06, bronze, 1.59);
    ext(g, [[-.05, 0], [.05, 0], [.06, -.05], [0, -.09], [-.06, -.05]], .007, bl, .002, 0, 0); cyl(g, .018, .018, .03, bronze, -.01); return g; };
  B.sasumata = () => { const g = new THREE.Group(); cyl(g, .017, .017, 1.9, wood, 0); cyl(g, .02, .02, .025, iron, 1.88);
    tube(g, arc(0, 2.0, .13, Math.PI, 0, 24).map(q => [q[0], q[1] + (q[1] < 2 ? 0 : 0), 0]).concat([]).map((q, i, a) => q), .009, iron);
    tube(g, [[-.13, 2.0], [-.13, 2.12]], .009, iron); tube(g, [[.13, 2.0], [.13, 2.12]], .009, iron); tube(g, [[0, 1.87], [0, 1.9]], .012, iron);
    for (const sd of [-1, 1]) for (let k = 0; k < 3; k++) { const s = add(g, new THREE.ConeGeometry(.006, .03, 8), st, sd * (.13 - .015), 1.96 + k * .05); s.rotation.z = sd * Math.PI / 2; }
    for (let k = 0; k < 5; k++) for (const a of [0, 2.1, 4.2]) { const s = add(g, new THREE.ConeGeometry(.005, .035, 8), iron, Math.cos(a + k) * .022, 1.55 + k * .06, Math.sin(a + k) * .022); s.rotation.z = Math.cos(a + k) > 0 ? -1.2 : 1.2; } return g; };
  B.blowgun = (len) => () => { const g = new THREE.Group(); lathe(g, [[.008, 0], [.014, 0], [.014, len], [.008, len]], bamboo, 0, 20); for (let k = 1; k < len / .3; k++) ring(g, .0145, .002, bamboo, k * .3);
    lathe(g, [[.008, -.04], [.022, -.04], [.016, 0], [.008, 0]], brass); cyl(g, .016, .016, .02, brass, len - .02); cyl(g, .0155, .0155, .03, lea, .2); return g; };
  B.kama = (g, y0 = 0) => { cyl(g, .016, .018, .36, woodL, y0); cyl(g, .019, .019, .02, iron, y0 + .34); ext(g, [[0, 0], [.02, .015], [.12, .02], [.2, -.01], [.12, .005], [.02, -.01]], .005, bl, .0015, 0, y0 + .345); };
  B.kusarigama = () => { const g = new THREE.Group(); B.kama(g, 0); chain(g, [[0, 0], [-.05, -.12], [.08, -.22], [.18, -.12], [.26, .02], [.3, .18]], .008); const w = lathe(g, [[0, -.035], [.024, -.025], [.028, .0], [.024, .025], [0, .035]], iron); w.position.set(.3, .2, 0); return g; };
  B.chijiriki = () => { const g = new THREE.Group(); cyl(g, .017, .017, 1.3, wood, 0); for (const y of [.05, 1.2]) cyl(g, .019, .019, .02, iron, y); cyl(g, .019, .012, .08, iron, 1.3);
    chain(g, [[0, 1.38], [.08, 1.32], [.16, 1.2], [.2, 1.05]], .007); const b = sph(g, .04, ironR, .2, 1.0); for (let k = 0; k < 14; k++) { const v = new V3(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize(); const s = add(g, new THREE.ConeGeometry(.007, .025, 6), iron, .2 + v.x * .045, 1.0 + v.y * .045, v.z * .045); s.quaternion.setFromUnitVectors(new V3(0, 1, 0), v); } return g; };
  B.threeSec = () => { const g = new THREE.Group(); const segs = [[-.18, 0, .2], [0, .05, 0], [.18, 0, -.2]], L = .6; const ends = [];
    for (const [x, y, rz] of segs) { const s = add(g, new THREE.CylinderGeometry(.018, .018, L, 16), woodL, x, y + L / 2); s.rotation.z = rz; for (const yy of [-L / 2 + .02, L / 2 - .02]) { const r = add(g, new THREE.CylinderGeometry(.02, .02, .015, 16), iron); r.position.copy(new V3(0, yy, 0).applyEuler(s.rotation).add(s.position)); r.rotation.copy(s.rotation); } ends.push([new V3(0, -L / 2, 0).applyEuler(s.rotation).add(s.position), new V3(0, L / 2, 0).applyEuler(s.rotation).add(s.position)]); }
    chain(g, [[ends[0][1].x, ends[0][1].y], [(ends[0][1].x + ends[1][1].x) / 2, ends[0][1].y + .06], [ends[1][1].x, ends[1][1].y]], .006); chain(g, [[ends[1][0].x, ends[1][0].y], [(ends[1][0].x + ends[2][0].x) / 2, ends[1][0].y - .06], [ends[2][0].x, ends[2][0].y]], .006); return g; };
  B.sodegarami = () => { const g = new THREE.Group(); cyl(g, .016, .016, 1.8, wood, 0); cyl(g, .02, .02, .3, iron, 1.5);
    for (let k = 0; k < 6; k++) for (const a of [0, Math.PI]) { const y = 1.55 + k * .045, s = add(g, new THREE.ConeGeometry(.005, .045, 6), iron, Math.cos(a + k * .5) * .03, y, Math.sin(a + k * .5) * .03); s.rotation.z = -Math.cos(a + k * .5) * 1.0; }
    cyl(g, .012, .012, .2, iron, 1.82, 12, 0, 0).rotation.z = Math.PI / 2; const cb = g.children[g.children.length - 1]; cb.position.set(0, 1.83, 0);
    for (let k = 0; k < 7; k++) { const x = -.09 + k * .03; tube(g, [[x, 1.83], [x, 1.88], [x - .012, 1.9]], .004, st); tube(g, [[x, 1.83], [x, 1.79], [x + .012, 1.77]], .004, st); } return g; };
  B.nageyari = () => { const g = new THREE.Group(); cyl(g, .012, .013, .95, woodL, 0); cyl(g, .015, .013, .05, brass, .93); spearHead(g, .14, .03, .98); return g; };
  B.umayari = () => { const g = new THREE.Group(); cyl(g, .018, .02, 2.4, lacq, 0); cyl(g, .02, .02, .02, brass, 0); cyl(g, .021, .019, .09, brass, 2.36); lathe(g, [[0, 0], [.012, .002], [.01, .02], [0, .03]], brass, -.02);
    ext(g, [[0, .4], [.022, .3], [.026, .12], [.016, 0], [-.016, 0], [-.026, .12], [-.022, .3]], .014, bl, .003, 0, 2.45); add(g, new THREE.BoxGeometry(.002, .35, .016), stD, 0, 2.66); return g; };
  B.shuriken = () => { const g = new THREE.Group(); const star = (n, R, r) => Array.from({ length: n * 2 }, (_, i) => { const a = i / (n * 2) * TAU + Math.PI / 2, q = i % 2 ? r : R; return [Math.cos(a) * q, Math.sin(a) * q]; });
    const s1 = ext(g, star(4, .055, .014), .004, st, .0015, -.06, .07); const s2 = ext(g, star(8, .05, .024), .004, stD, .0015, .06, .07); s2.rotation.z = .2;
    for (const [x] of [[-.06], [.06]]) { const h = add(g, new THREE.CylinderGeometry(.006, .006, .02, 12), M(0x101010), x, .07, 0); h.rotation.x = Math.PI / 2; }
    for (let k = 0; k < 2; k++) { const b = lathe(g, [[0, 0], [.004, .005], [.004, .13], [0, .16]], st, 0, 8); b.position.set(-.03 + k * .06, -.12, 0); b.rotation.z = -.4 + k * .8; } return g; };
  B.siangham = () => { const g = new THREE.Group(); wrapGrip(g, 0, .12, .013, lea, leaR); sph(g, .018, brass, 0, -.01); const dg = tube(g, [[0, .13], [.05, .1], [.055, .03], [.02, -.01]], .004, brass);
    ext(g, [[-.04, 0], [.04, 0], [.03, .015], [-.03, .015]], .012, brass, .002, 0, .12); ext(g, [[-.01, 0], [.01, 0], [.012, .2], [.03, .34], [.01, .3], [-.006, .22]], .005, bl, .0015, 0, .135); return g; };
  B.goad = () => { const g = new THREE.Group(); cyl(g, .016, .016, .7, wood, 0); cyl(g, .02, .016, .06, brass, .68); for (const y of [.15, .4]) ring(g, .0165, .003, brass, y);
    lathe(g, [[.012, 0], [.009, .1], [0, .2]], st, .74, 12); tube(g, [[0, .78], [.05, .76], [.09, .72], [.1, .66], [.085, .63]], .006, st); add(g, new THREE.ConeGeometry(.006, .02, 8), st, .084, .62).rotation.z = Math.PI * .9; return g; };
  B.kawanaga = () => { const g = new THREE.Group(); const pts = []; for (let i = 0; i <= 80; i++) { const t = i / 80, a = t * TAU * 3.2, r = .12 - t * .02; pts.push([Math.cos(a) * r, t * .1 + Math.sin(t * 9) * .01, Math.sin(a) * r * .5]); } pts.push([.1, .2, 0], [.08, .35, 0], [0, .45, 0]); tube(g, pts, .006, cord, false, 300);
    ring(g, .02, .005, iron, .46); cyl(g, .01, .01, .1, iron, .47); for (let k = 0; k < 3; k++) { const a = k / 3 * TAU; const pts2 = [[0, .56], [Math.cos(a) * .04, .55, Math.sin(a) * .04], [Math.cos(a) * .07, .58, Math.sin(a) * .07], [Math.cos(a) * .07, .63, Math.sin(a) * .07], [Math.cos(a) * .05, .64, Math.sin(a) * .05]]; tube(g, pts2, .006, iron); } return g; };
  B.warfan = () => { const g = new THREE.Group(); const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#e8dcc0'; x.fillRect(0, 0, 512, 256); x.fillStyle = '#b81a14'; x.beginPath(); x.arc(256, 256, 120, Math.PI, 0); x.fill(); x.fillStyle = 'rgba(0,0,0,.12)'; for (let k = 0; k < 16; k++) x.fillRect(k * 32, 0, 1.5, 256);
    const tx = new THREE.CanvasTexture(c); tx.encoding = THREE.sRGBEncoding; const R = .3, r = .06, n = 32; const pos = [], uv = [], idx = [];
    for (let i = 0; i <= n; i++) { const a = Math.PI * .1 + Math.PI * .8 * i / n, z = (i % 2) * .008; pos.push(Math.cos(a) * r, Math.sin(a) * r, z, Math.cos(a) * R, Math.sin(a) * R, z); uv.push(1 - i / n, .75, 1 - i / n, 0); uv[uv.length - 3] = 0; uv[uv.length - 1] = 1; if (i) { const b = i * 2; idx.push(b - 2, b - 1, b, b, b - 1, b + 1); } }
    for (let i = 0; i <= n; i++) { uv[i * 4 + 1] = 0; uv[i * 4 + 3] = 1; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals(); add(g, geo, M(0xffffff, { map: tx, side: THREE.DoubleSide, roughness: .8 }));
    for (let i = 0; i <= n; i += 4) { const a = Math.PI * .1 + Math.PI * .8 * i / n; const rb = add(g, new THREE.BoxGeometry(.006, R + .01, .004), i === 0 || i === n ? iron : lacq, Math.cos(a) * (R / 2 + .005), Math.sin(a) * (R / 2 + .005), .006); rb.rotation.z = a - Math.PI / 2; }
    for (const a of [Math.PI * .1, Math.PI * .9]) { const rb = add(g, new THREE.BoxGeometry(.016, R + .03, .01), iron, Math.cos(a) * (R / 2), Math.sin(a) * (R / 2), .01); rb.rotation.z = a - Math.PI / 2; }
    add(g, new THREE.CylinderGeometry(.012, .012, .03, 16), brass, 0, 0).rotation.x = Math.PI / 2; tube(g, [[0, 0, .01], [.01, -.06], [-.01, -.12]], .004, red); sph(g, .012, red, -.01, -.14, 0, [1, 2, 1]); g.position.y = -.1; const h = new THREE.Group(); h.add(g); return h; };
  B.kaasinke = () => { const g = new THREE.Group(); const a = add(g, new THREE.CylinderGeometry(.017, .019, .9, 16), woodL, 0, .45); const b = add(g, new THREE.CylinderGeometry(.017, .017, .3, 16), woodL, .12, 1.07); b.rotation.z = -.5;
    for (const y of [.02, .88]) cyl(g, .02, .02, .02, iron, y); const e = new V3(0, -.15, 0).applyEuler(b.rotation).add(b.position); chain(g, [[0, .9], [.03, .95], [e.x, e.y]], .006); return g; };
  B.whip = () => { const g = new THREE.Group(); wrapGrip(g, 0, .2, .016, lea, leaR); sph(g, .02, brass, 0, -.005); cyl(g, .018, .016, .02, brass, .2);
    const c = new THREE.CatmullRomCurve3([[0, .22], [.02, .4], [.15, .6], [.3, .62], [.4, .5], [.38, .35], [.25, .3], [.2, .42]].map(q => new V3(q[0], q[1], 0))), n = 70;
    for (let i = 0; i < n; i++) { const t = i / n, q = c.getPointAt(t), tg = c.getTangentAt(t), r = .014 * (1 - t * .8); const s = add(g, new THREE.SphereGeometry(r, 10, 8), i % 2 ? lea : leaR, q.x, q.y, q.z); s.scale.set(1, 1.6, 1); s.quaternion.setFromUnitVectors(new V3(0, 1, 0), tg); s.rotateY(i % 2 ? .8 : -.8); }
    tube(g, [[.2, .42], [.18, .48], [.14, .5]], .002, cord); return g; };
  B.bow = (L, recurve) => () => { const g = new THREE.Group(); const gy = recurve ? L / 2 : L * .36; const pts = []; for (let i = 0; i <= 30; i++) { const t = i / 30, y = t * L, d = (y - gy) / (recurve ? L / 2 : L * .64); const yy = t * L; let x = .09 * (1 - Math.pow((y - L / 2) / (L / 2), 2)) * (recurve ? 1.4 : 1);
      if (recurve && Math.abs(t - .5) > .38) x -= (Math.abs(t - .5) - .38) * 1.2; pts.push([x, yy]); }
    const c = new THREE.CatmullRomCurve3(pts.map(q => new V3(q[0], q[1], 0))); const geo = new THREE.TubeGeometry(c, 120, recurve ? .011 : .012, 10); { const pa = geo.attributes.position; }
    add(g, geo, recurve ? woodM('#3a2414', '10,4,2', .4) : lacq); for (let k = 0; k < 14; k++) { const t = recurve ? .2 + k * .045 : .05 + k * .065, q = c.getPointAt(t); const rr = add(g, new THREE.TorusGeometry(.0125, .0025, 6, 14), recurve ? bone() : lacqR, q.x, q.y); rr.rotation.x = Math.PI / 2; }
    const gq = c.getPointAt(recurve ? .5 : gy / L); const grip = add(g, new THREE.CylinderGeometry(.016, .016, .12, 14), lea, gq.x, gq.y);
    const e0 = pts[recurve ? 1 : 0], e1 = pts[recurve ? 29 : 30]; tube(g, [[e0[0] - .002, e0[1]], [e1[0] - .002, e1[1]]], .0018, M(0xe8e0c8, { roughness: .9 }), false, 4); return g; };
  const bone = () => M(0xe4dac2, { roughness: .5 });
  B.quiver = () => { const g = new THREE.Group(); lathe(g, [[0, 0], [.055, 0], [.06, .05], [.06, .5], [.065, .52], [.06, .53]], lacq, 0, 28); for (const y of [.08, .3, .48]) ring(g, .062, .005, brass, y); tube(g, [[.06, .1], [.09, .3], [.065, .5]], .005, cord);
    for (let k = 0; k < 6; k++) { const a = k / 6 * TAU, x = Math.cos(a) * .03, z = Math.sin(a) * .03, tilt = (k - 2.5) * .05; const ar = new THREE.Group(); g.add(ar); ar.position.set(x, .3, z); ar.rotation.z = tilt;
      add(ar, new THREE.CylinderGeometry(.004, .004, .62, 8), bamboo, 0, .31); spearHead(ar, .05, .014, .62, st, .003); for (let f = 0; f < 3; f++) { const fe = add(ar, new THREE.PlaneGeometry(.02, .09), k % 2 ? featB : feath, 0, .06); fe.rotation.y = f / 3 * TAU; fe.translateX(.01); } }
    return g; };
  B.muton = () => { const g = new THREE.Group(); lathe(g, [[0, -.01], [.016, 0], [.017, .14], [.024, .2], [.034, .3], [.036, .36], [.028, .4], [0, .41]], woodD); wrapGrip(g, .01, .14, .018, lea, leaR); for (let k = 0; k < 10; k++) { const a = k / 10 * TAU; sph(g, .006, iron, Math.cos(a) * .036, .33, Math.sin(a) * .036); } return g; };
  B.trident = 'trident';
  // ---------- catalog ----------
  const W = kind => () => { const o = A.itemObject('weapons', { w: kind }); o.rotation.z = 0; const h = new THREE.Group(); h.add(o); return h; };
  const SEC = [
    ['ARMOUR & AXES', [['Kote', () => B.kote(false)], ['Spike Kote', () => B.kote(true)], ['Kapak', W('axe')], ['Masakari', W('masakari')], ['Zaghnal', W('zaghnal')]]],
    ['POLEARMS', [['Bisento', W('bisento')], ['Magari Yari', W('jumonji')], ['Sang kauw', W('trident')], ['Lajintang', B.lajintang], ['Sasumata', B.sasumata], ['Sodegarami', B.sodegarami], ['Naginata', W('naginata')], ['Kamayari', W('kamayari')], ['Qiang', W('qiang')], ['Yari', W('spear')], ['Uma-yari', B.umayari], ['Nage-yari', B.nageyari], ['Goad', B.goad]]],
    ['SWORDS & BLADES', [['Katana', W('katana')], ['Wakizashi', W('wakizashi')], ['Ninja-to', W('ninjato')], ['Nodachi', W('nodachi')], ['Nagamaki', W('nagamaki')], ['Da dao', W('dadao')], ['Tolwar', W('tulwar')], ['Dalwel', B.dalwel], ['Khandar', B.khandar], ['Tao-kien', B.taokien], ['Kora', B.kora], ['Butterfly sword', W('butterfly')], ['Shikomi-zue', B.shikomi]]],
    ['DAGGERS & HAND WEAPONS', [['Katar', W('katar')], ['Kukri', W('kukri')], ['Kozuka', B.kozuka], ['Siangham', B.siangham], ['Sai', W('sai')], ['Jitte', W('jitte')], ['Kama', W('kama')], ['Nekode', B.nekode], ['Tonfa', B.tonfa], ['War fan', B.warfan], ['Fakimi-bari', B.fukumi]]],
    ['CHAINS & FLEXIBLE', [['Nunchaku', B.nunchaku], ['Three-section staff', B.threeSec], ['Kaa sin ke', B.kaasinke], ['Chain', B.chain], ['Kusari-gama', B.kusarigama], ['Chijiriki', B.chijiriki], ['Kawanaga', B.kawanaga], ['Pi bian', B.whip]]],
    ['CLUBS & MALLETS', [['Dai Tsuchi', W('daitsuchi')], ['Tetsubo', W('tetsubo')], ['Muton', B.muton], ['Saan tao fung, light', () => { const h = W('suantou')(); h.scale.setScalar(.8); return h; }], ['Saan tao fung, heavy', () => { const h = W('suantou')(); h.scale.set(1.25, 1.25, 1.25); return h; }]]],
    ['BOWS & MISSILES', [['Dai-kyo', B.bow(2.2, false)], ['Gong jian', B.bow(1.3, true)], ['Arrows & quiver', B.quiver], ['Blowgun', B.blowgun(1.2)], ['Greater blowgun', B.blowgun(1.9)], ['Chakram', B.chakram], ['Shuriken', B.shuriken]]]
  ];
  // ---------- renderer ----------
  const S = 440, R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95; R.setPixelRatio(1); R.setSize(S, S, false);
  const sc = new THREE.Scene(), es = new THREE.Scene(); es.background = new THREE.Color(0x060607);
  const pan = (w, h, c, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
  pan(4, 1.6, 0xffffff, 4, 5, 4); pan(1.2, 5, 0x9aa8c0, -6, 2, 1); pan(6, .6, 0xd8cfc0, 0, -1, 7); pan(2.5, 2.5, 0x6a7890, -2, 3, -6); pan(1, 4, 0xffffff, 5, 1, -3);
  sc.environment = new THREE.PMREMGenerator(R).fromScene(es, .04).texture;
  sc.add(new THREE.HemisphereLight(0xf4f0ea, 0x22242a, .45)); const key = new THREE.DirectionalLight(0xfff4e6, 1.4); key.position.set(3, 4, 3.5); sc.add(key);
  const rim = new THREE.DirectionalLight(0xc8d8ff, 1.1); rim.position.set(-3, 2, -3); sc.add(rim); const fill = new THREE.DirectionalLight(0xc8d4ff, .35); fill.position.set(-3, 1, 2); sc.add(fill);
  const cam = new THREE.PerspectiveCamera(24, 1, .01, 100);
  const COLS = 6, CW = 440, CH = 500, HDR = 90, PAD = 40;
  let H = 170; for (const [, items] of SEC) H += HDR + Math.ceil(items.length / COLS) * CH; H += 40;
  const cv = document.createElement('canvas'); cv.width = COLS * CW + PAD * 2; cv.height = H; const x = cv.getContext('2d');
  x.fillStyle = '#18191c'; x.fillRect(0, 0, cv.width, cv.height); x.textAlign = 'center'; x.fillStyle = '#ece6d6'; x.font = '600 64px Georgia, serif'; if ('letterSpacing' in x) x.letterSpacing = '10px'; x.fillText('HISTORICAL WEAPONS & MARTIAL GEAR', cv.width / 2, 105); if ('letterSpacing' in x) x.letterSpacing = '0px';
  x.strokeStyle = '#6d6656'; x.lineWidth = 2; x.beginPath(); x.moveTo(cv.width / 2 - 700, 132); x.lineTo(cv.width / 2 + 700, 132); x.stroke();
  let oy = 170; const errs = [];
  for (const [title, items] of SEC) {
    x.textAlign = 'left'; x.fillStyle = '#b8ad94'; x.font = '600 34px Georgia, serif'; if ('letterSpacing' in x) x.letterSpacing = '5px'; x.fillText(title, PAD + 10, oy + 55); if ('letterSpacing' in x) x.letterSpacing = '0px';
    x.strokeStyle = '#3a3a3e'; x.beginPath(); x.moveTo(PAD + 10, oy + 72); x.lineTo(cv.width - PAD - 10, oy + 72); x.stroke(); oy += HDR;
    items.forEach(([name, fn], i) => {
      const col = i % COLS, row = Math.floor(i / COLS), ox = PAD + col * CW, cy = oy + row * CH;
      let obj; try { obj = fn(); } catch (e) { errs.push(name + ': ' + e.message); return; }
      const round = ['Chakram', 'Shuriken', 'War fan', 'Nekode', 'Kote', 'Spike Kote', 'Nunchaku', 'Three-section staff', 'Kawanaga', 'Pi bian', 'Kusari-gama', 'Fakimi-bari', 'Chain', 'Arrows & quiver'].includes(name);
      obj.updateMatrixWorld(true); const ob = new THREE.Box3().setFromObject(obj), olen = ob.max.y - ob.min.y, topL = obj.worldToLocal(new V3((ob.min.x + ob.max.x) / 2, ob.max.y - Math.min(.24, olen * .14), (ob.min.z + ob.max.z) / 2)), inset = !round && olen > 1.0;
      const holder = new THREE.Group(); holder.add(obj); if (!round) holder.rotation.z = -.72; holder.rotation.y = round ? .35 : .45; if (name === 'Kote' || name === 'Spike Kote') { holder.rotation.z = -.9; holder.rotation.y = .9; }
      const rg = new THREE.Group(); rg.add(holder); sc.add(rg); rg.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(rg), c = box.getCenter(new V3()), sz = box.getSize(new V3()); rg.position.sub(c); rg.updateMatrixWorld(true);
      const rad = Math.max(sz.x, sz.y) * .5 * 1.12 + .01, dist = rad / Math.tan(cam.fov * Math.PI / 360);
      cam.position.set(0, 0, dist + sz.z); cam.near = dist * .05; cam.far = dist * 4; cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
      R.setClearColor(0, 0); R.render(sc, cam);
      let insetImg = null;
      if (inset) { const tp = obj.localToWorld(topL.clone()), d2 = .3 / Math.tan(cam.fov * Math.PI / 360); cam.position.set(tp.x + d2 * .25, tp.y + d2 * .1, tp.z + d2); cam.near = .01; cam.far = 50; cam.lookAt(tp); cam.updateProjectionMatrix();
        const c2 = document.createElement('canvas'); c2.width = c2.height = S; const full = document.createElement('canvas'); full.width = full.height = S; full.getContext('2d').drawImage(R.domElement, 0, 0);
        R.render(sc, cam); c2.getContext('2d').drawImage(R.domElement, 0, 0); insetImg = c2; R.domElement._full = full; }
      sc.remove(rg);
      const gr = x.createRadialGradient(ox + CW / 2, cy + 210, 20, ox + CW / 2, cy + 210, 260); gr.addColorStop(0, '#2a2c32'); gr.addColorStop(1, 'rgba(24,25,28,0)'); x.fillStyle = gr; x.fillRect(ox, cy, CW, CH - 40);
      x.drawImage(insetImg ? R.domElement._full : R.domElement, ox, cy, S, S);
      if (insetImg) { const ix = ox + 92, iy = cy + 92, ir = 82; x.save(); x.beginPath(); x.arc(ix, iy, ir, 0, TAU); x.fillStyle = '#222429'; x.fill(); x.clip(); x.drawImage(insetImg, ix - ir * 1.25, iy - ir * 1.25, ir * 2.5, ir * 2.5); x.restore(); x.strokeStyle = '#6d6656'; x.lineWidth = 2; x.beginPath(); x.arc(ix, iy, ir, 0, TAU); x.stroke(); } x.textAlign = 'center'; x.fillStyle = '#f4f4f2'; x.font = '500 27px Georgia, serif'; x.fillText(name, ox + CW / 2, cy + S + 32);
    });
    oy += Math.ceil(items.length / COLS) * CH;
  }
  if (errs.length) console.error('WCHART ' + errs.join(' | '));
  window.__werrs = errs;
  return cv.toDataURL('image/png');
};
