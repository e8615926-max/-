const fs = require('fs');
module.exports = async (p, ev) => { await ev(() => { window.__STAND = true; });
  const L0 = [['hk24','Cervelliere',0],['hk25','Nasal Helm',0],['hk7','Barbute',1],['hk26','Pothelm',2],['hk27','Heraldic Greathelm',1],['hk28','Sugarloaf Greathelm',1],['gKettleLite','Kettle Hat',0],['hk29','High Top Kettle Hat',0],['hk30','Open Bascinet',0],['hk1','Hounskull Bascinet',1],['hk31','Klappvisor Bascinet',2],['hk32','Great Bascinet',1],['hk33','Frogmouth Helm',1],['hk34','Heraldic Barred Helm',1],['hk35','Visored Kettle Hat',1],['hk36','Flame Sallet',1],['hk37','Articulated Sallet',1],['hk38','Bellows Sallet',1],['hk10','Armet',1],['hk39','Maximilian Armet',1]];
  const L = JSON.parse(process.env.LIST || 'null') || L0;
  const BG = process.env.BG || '#1c1e22', TITLE = process.env.TITLE ?? 'MEDIEVAL HELMETS';
  const only = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;
  const url = await ev(([L, only, BG, TITLE, ZOOM, VIEW]) => {
    const A = __arena, S = 620;
    const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95; R.setPixelRatio(1); R.setSize(S, S, false);
    R.physicallyCorrectLights = false;
    const sc = new THREE.Scene();
    // studio environment for reflections
    const es = new THREE.Scene(); es.background = new THREE.Color(0x060607);
    const pan = (w, h, c, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    pan(4, 1.6, 0xffffff, 4, 5, 4); pan(1.2, 5, 0x9aa8c0, -6, 2, 1); pan(6, .6, 0xd8cfc0, 0, -1, 7); pan(10, 10, 0x0c0d10, 0, -6, 0); pan(2.5, 2.5, 0x6a7890, -2, 3, -6); pan(1, 4, 0xffffff, 5, 1, -3);
    const pm = new THREE.PMREMGenerator(R); sc.environment = pm.fromScene(es, .04).texture;
    sc.add(new THREE.HemisphereLight(0xf4f0ea, 0x22242a, .35));
    const key = new THREE.DirectionalLight(0xfff4e6, 1.5); key.position.set(3, 4, 3.5); sc.add(key);
    const fill = new THREE.DirectionalLight(0xc8d4ff, .45); fill.position.set(-3, 1.5, 2); sc.add(fill);
    const rim = new THREE.DirectionalLight(0xffffff, .9); rim.position.set(-2, 3, -4); sc.add(rim);
    const cam = new THREE.PerspectiveCamera(28, 1, .05, 50);
    const tan = new THREE.MeshLambertMaterial({ color: 0x5a3a22 });
    const bustD = new THREE.MeshStandardMaterial({ color: 0x020202, roughness: .5, metalness: .2, envMapIntensity: .25 });
    const darkH = new THREE.MeshStandardMaterial({ color: 0x0c0c0e, roughness: 1, metalness: 0, envMapIntensity: 0 });
    const stoneM = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const q = c.getContext('2d'); q.fillStyle = '#2a2826'; q.fillRect(0, 0, 256, 256); for (let i = 0; i < 3000; i++) { const v = 20 + Math.random() * 40; q.fillStyle = `rgba(${v},${v - 2},${v - 4},.5)`; q.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 3, 1 + Math.random() * 3); } q.strokeStyle = 'rgba(0,0,0,.4)'; for (let i = 0; i < 8; i++) { q.beginPath(); let x = Math.random() * 256, y = Math.random() * 256; q.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (Math.random() - .5) * 40; y += (Math.random() - .5) * 40; q.lineTo(x, y); } q.stroke(); }
      const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return new THREE.MeshStandardMaterial({ map: t, roughness: .85, metalness: 0, envMapIntensity: .2, bumpMap: t, bumpScale: .004 }); })();
    const postM = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const q = c.getContext('2d'); q.fillStyle = '#2a1a10'; q.fillRect(0, 0, 64, 256); for (let i = 0; i < 50; i++) { q.strokeStyle = `rgba(8,4,2,${.2 + Math.random() * .4})`; q.lineWidth = .5 + Math.random() * 2; const x = Math.random() * 64; q.beginPath(); q.moveTo(x, 0); q.lineTo(x + Math.sin(i) * 3, 256); q.stroke(); }
      const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return new THREE.MeshStandardMaterial({ map: t, roughness: .5, metalness: 0, envMapIntensity: .35 }); })();
    const baseM = new THREE.MeshLambertMaterial({ color: 0x020203 });
    const baseT = new THREE.MeshStandardMaterial({ color: 0x050506, roughness: .5, metalness: .1, envMapIntensity: .1 });
    // mail material from the nasal helm
    let mail = null; { const g = new THREE.Group(); A.buildCatalogHelmet('hk25', g); g.traverse(o => { if (o.material && o.material.userData && o.material.userData.uid === 'mail') mail = o.material; }); }
    mail = mail.clone(); mail.map = mail.map.clone(); mail.map.needsUpdate = true; mail.map.repeat.set(22, 5); mail.bumpMap = mail.map; mail.bumpScale = .006; mail.color.set(0x5a5d63); mail.metalness = .7; mail.roughness = .42;
    const V2 = THREE.Vector2;
    const out = []; const cv = document.createElement('canvas'); const COLS = 4, CW = 560, CH = 640, TOP = 170;
    cv.width = COLS * CW + 80; cv.height = TOP + Math.ceil(L.length / 4) * CH + 40; const x2 = cv.getContext('2d');
    x2.fillStyle = BG; x2.fillRect(0, 0, cv.width, cv.height);
    x2.fillStyle = '#e4ddcc'; x2.font = '600 64px Georgia, serif'; x2.textAlign = 'center';
    if (x2.letterSpacing !== undefined) x2.letterSpacing = '10px';
    x2.fillText(TITLE, cv.width / 2, 108);
    x2.strokeStyle = '#6d6656'; x2.lineWidth = 2; x2.beginPath(); x2.moveTo(cv.width / 2 - 420, 135); x2.lineTo(cv.width / 2 + 420, 135); x2.stroke();
    if (x2.letterSpacing !== undefined) x2.letterSpacing = '0px';
    L.forEach(([id, name, av], i) => {
      if (only && !only.includes(i + 1)) return;
      const root = new THREE.Group(); sc.add(root);
      // display base
      const STAND = !!window.__STAND; const b1 = new THREE.Mesh(new THREE.CylinderGeometry(.34, .36, .05, 64), baseM); b1.position.y = -.415; if (!STAND) root.add(b1);
      { const sc2 = document.createElement('canvas'); sc2.width = sc2.height = 128; const q = sc2.getContext('2d'), rg = q.createRadialGradient(64, 64, 20, 64, 64, 64); rg.addColorStop(0, 'rgba(0,0,0,.85)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = rg; q.fillRect(0, 0, 128, 128);
        const sh0 = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc2), transparent: true, depthWrite: false })); sh0.rotation.x = -Math.PI / 2; sh0.position.y = -.442; root.add(sh0); }
      const b2 = new THREE.Mesh(new THREE.CylinderGeometry(.3, .32, .03, 64), baseT); b2.position.y = -.375; if (!STAND) root.add(b2);
      // mannequin bust
      if (STAND) { // stone plinth + dark wooden post, top hidden inside the helmet
        const p1 = new THREE.Mesh(new THREE.CylinderGeometry(.2, .23, .07, 8), stoneM); p1.position.y = -.34; root.add(p1);
        const p2 = new THREE.Mesh(new THREE.CylinderGeometry(.16, .18, .04, 8), stoneM); p2.position.y = -.285; root.add(p2);
        const po = new THREE.Mesh(new THREE.CylinderGeometry(.026, .032, .5, 16), postM); po.position.y = -.03; root.add(po);
        const cap = new THREE.Mesh(new THREE.SphereGeometry(.06, 20, 12), postM); cap.scale.set(1, .6, 1); cap.position.y = .2; root.add(cap);
      } else {
      const sh = new THREE.Mesh(new THREE.SphereGeometry(.2, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), tan); sh.scale.set(1.25, .55, .7); sh.position.y = -.36; root.add(sh);
      const nk = new THREE.Mesh(new THREE.CylinderGeometry(.062, .075, .26, 32), tan); nk.position.set(0, -.17, -.005); root.add(nk);
      const DARKB = BG !== '#1c1e22', bm = DARKB ? bustD : tan; sh.material = bm; nk.material = bm; const hm = av || DARKB ? darkH : tan; const cr = new THREE.Mesh(new THREE.SphereGeometry(.15, 40, 30), hm); cr.scale.set(.93, 1.06, 1.04); cr.position.set(0, .2, .02); root.add(cr);
      const jw = new THREE.Mesh(new THREE.SphereGeometry(.11, 32, 24), hm); jw.scale.set(.88, 1.05, .95); jw.position.set(0, .07, .055); root.add(jw);
      }
      if (av === 1 && !STAND) { // mail aventail falling to the shoulders
        const pts = [[.105, .06], [.11, .0], [.115, -.07], [.15, -.15], [.21, -.23], [.25, -.27], [.255, -.285]].map(q => new V2(q[0], q[1]));
        const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), mail); m.scale.set(1, 1, .85); root.add(m);
      }
      const h = new THREE.Group(); root.add(h);
      if (id.startsWith('hk')) A.buildCatalogHelmet(id, h); else if (A.ROMAN_H.includes(id)) A.romanHelmet(id, h, new THREE.MeshStandardMaterial({ color: 0x6a1410 }), 0x8a6a3a); else A.buildGeneralHelmet(id, h, null);
      if (STAND) h.traverse(o => { if (o.isMesh && o.material && !Array.isArray(o.material)) o.material.side = THREE.DoubleSide; });
      if (STAND && av === 1) { const pts = [[.105, .02], [.112, -.05], [.13, -.12], [.15, -.17]].map(q => new V2(q[0], q[1])); const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), mail); m.scale.set(1, 1, .9); root.add(m); }
      root.updateMatrixWorld(true);
      h.traverse(o => { if (o.material && !o.material.userData.chartEnv) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(mt => { mt.envMapIntensity = mt.metalness > .5 ? 1.4 : .3; mt.userData.chartEnv = 1; }); } });
      const CV = VIEW.includes('|') ? VIEW.split('|').map(q => q.split(',').map(Number)) : null; const c = CV ? new THREE.Vector3(...CV[1]) : new THREE.Vector3(0, ZOOM < .8 ? .16 : ZOOM < 1 ? .09 : .05, 0), d = CV ? new THREE.Vector3(...CV[0]).normalize().multiplyScalar(2.3 * ZOOM) : (VIEW === 'front' ? new THREE.Vector3(.12, .1, 1) : VIEW === 'side' ? new THREE.Vector3(1, .12, .25) : VIEW === 'back' ? new THREE.Vector3(-.6, .2, -.8) : VIEW === 'under' ? new THREE.Vector3(-.45, -.42, -.8) : new THREE.Vector3(.68, .16, .72)).normalize().multiplyScalar(2.3 * ZOOM);
      cam.position.copy(c).add(d); cam.lookAt(c); cam.updateProjectionMatrix();
      R.setClearColor(0x000000, 0); R.render(sc, cam);
      const col = i % 4, row = Math.floor(i / 4), inRow = Math.min(4, L.length - row * 4), ox = 40 + col * CW + (4 - inRow) * CW / 2, oy = TOP + row * CH;
      const gr = x2.createRadialGradient(ox + CW / 2, oy + 270, 20, ox + CW / 2, oy + 270, 300); gr.addColorStop(0, '#2c2f36'); gr.addColorStop(1, 'rgba(24,25,28,0)');
      x2.fillStyle = gr; x2.fillRect(ox, oy, CW, CH);
      x2.drawImage(R.domElement, ox + (CW - 560) / 2, oy, 560, 560);
      x2.fillStyle = '#f2f2f0'; x2.font = '500 28px Georgia, serif'; x2.textAlign = 'center';
      x2.fillText(/^\d+\./.test(name) ? name : `${i + 1}. ${name}`, ox + CW / 2, oy + 598);
      sc.remove(root);
    });
    return cv.toDataURL('image/png');
  }, [L, only, BG, TITLE, +(process.env.ZOOM || 1), process.env.VIEW || '']);
  fs.writeFileSync(process.env.OUT || '/home/user/-/previews/helmet_chart_en.png', Buffer.from(url.split(',')[1], 'base64'));
};
