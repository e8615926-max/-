const fs = require('fs');
// all game weapons (ARMORY.weapons) and shields (ARMORY.shields) in the same studio as the armour catalog, Russian names
module.exports = async (p, ev) => {
  const url = await ev(() => {
    const A = __arena, V3 = THREE.Vector3, TAU = Math.PI * 2, W = A.ARMORY.weapons, S = A.ARMORY.shields;
    const COLS = 9, CW = 290, IH = 500, CH = 560, SH = 330, SCH = 390, PAD = 40, TOP = 170, SEC = 120;
    const wRows = Math.ceil(W.length / COLS), sRows = Math.ceil(S.length / COLS);
    const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95; R.setPixelRatio(1);
    const sc = new THREE.Scene(), es = new THREE.Scene(); es.background = new THREE.Color(0x060607);
    const pan = (w, h, c, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    pan(4, 1.6, 0xffffff, 4, 5, 4); pan(1.2, 5, 0x9aa8c0, -6, 2, 1); pan(6, .6, 0xd8cfc0, 0, -1, 7); pan(2.5, 2.5, 0x6a7890, -2, 3, -6);
    sc.environment = new THREE.PMREMGenerator(R).fromScene(es, .04).texture;
    sc.add(new THREE.HemisphereLight(0xf4f0ea, 0x22242a, .6)); const key = new THREE.DirectionalLight(0xfff4e6, 1.35); key.position.set(3, 4, 3.5); sc.add(key);
    const rim = new THREE.DirectionalLight(0xc8d8ff, 1.0); rim.position.set(-3, 2, -3); sc.add(rim);
    const cam = new THREE.PerspectiveCamera(22, 1, .05, 100);
    const cv = document.createElement('canvas'); cv.width = COLS * CW + PAD * 2; cv.height = TOP + wRows * CH + SEC + sRows * SCH + 40; const x = cv.getContext('2d');
    x.fillStyle = '#18191c'; x.fillRect(0, 0, cv.width, cv.height); x.textAlign = 'center';
    const head = (t, y, sz) => { x.fillStyle = '#ece6d6'; x.font = `600 ${sz}px Georgia, serif`; if ('letterSpacing' in x) x.letterSpacing = '10px'; x.fillText(t, cv.width / 2, y); if ('letterSpacing' in x) x.letterSpacing = '0px'; x.strokeStyle = '#6d6656'; x.lineWidth = 2; x.beginPath(); x.moveTo(cv.width / 2 - 360, y + 27); x.lineTo(cv.width / 2 + 360, y + 27); x.stroke(); };
    head('ОРУЖИЕ', 105, 62);
    const cell = (obj, ox, oy, w, h, name, spin) => {
      R.setSize(w, h, false); cam.aspect = w / h; const g = new THREE.Group(); g.add(obj); g.rotation.y = spin; sc.add(g); g.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(g), c = box.getCenter(new V3()), sz = box.getSize(new V3()), tf = Math.tan(cam.fov * Math.PI / 360);
      const dist = Math.max(sz.y * .5 * 1.1 / tf, sz.x * .5 * 1.15 / (tf * cam.aspect));
      cam.position.set(c.x, c.y, c.z + dist + sz.z * .5); cam.lookAt(c); cam.updateProjectionMatrix(); R.setClearColor(0, 0); R.render(sc, cam); sc.remove(g);
      const gr = x.createRadialGradient(ox + w / 2, oy + h * .5, 20, ox + w / 2, oy + h * .5, h * .55); gr.addColorStop(0, '#2a2c32'); gr.addColorStop(1, 'rgba(24,25,28,0)'); x.fillStyle = gr; x.fillRect(ox, oy, w, h);
      x.drawImage(R.domElement, ox, oy); x.fillStyle = '#f4f4f2'; x.font = '500 22px Georgia, serif';
      const words = name.split(' '); let l1 = name, l2 = ''; if (x.measureText(name).width > w - 16) { let k = words.length - 1; while (k > 1 && x.measureText(words.slice(0, k).join(' ')).width > w - 16) k--; l1 = words.slice(0, k).join(' '); l2 = words.slice(k).join(' '); }
      x.fillText(l1, ox + w / 2, oy + h + 30); if (l2) x.fillText(l2, ox + w / 2, oy + h + 56); };
    W.forEach((it, i) => { const o = A.itemObject('weapons', it); o.rotation.z = 0; cell(o, PAD + (i % COLS) * CW, TOP + Math.floor(i / COLS) * CH, CW, IH, it.name, .45); });
    const sy = TOP + wRows * CH + 20; head('ЩИТЫ', sy + 60, 54);
    S.forEach((it, i) => { const o = A.itemObject('shields', it); cell(o, PAD + (i % COLS) * CW, sy + SEC + Math.floor(i / COLS) * SCH, CW, SH, it.name, .5); });
    return cv.toDataURL('image/png');
  });
  fs.writeFileSync(process.env.OUT || '/home/user/-/previews/weapons_all_catalog.png', Buffer.from(url.split(',')[1], 'base64'));
};
