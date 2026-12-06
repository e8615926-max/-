const fs = require('fs');
module.exports = async (p, ev) => {
  const url = await ev(() => {
    const A = __arena, V3 = THREE.Vector3, TAU = Math.PI * 2, list = A.ARMORY.armors;
    const CW = 380, IH = 600, CH = 660, COLS = 6, PAD = 40, TOP = 170;
    const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95; R.setPixelRatio(1); R.setSize(CW, IH, false);
    const sc = new THREE.Scene(), es = new THREE.Scene(); es.background = new THREE.Color(0x060607);
    const pan = (w, h, c, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
    pan(4, 1.6, 0xffffff, 4, 5, 4); pan(1.2, 5, 0x9aa8c0, -6, 2, 1); pan(6, .6, 0xd8cfc0, 0, -1, 7); pan(2.5, 2.5, 0x6a7890, -2, 3, -6);
    sc.environment = new THREE.PMREMGenerator(R).fromScene(es, .04).texture;
    sc.add(new THREE.HemisphereLight(0xf4f0ea, 0x22242a, .6)); const key = new THREE.DirectionalLight(0xfff4e6, 1.35); key.position.set(3, 4, 3.5); sc.add(key);
    const rim = new THREE.DirectionalLight(0xc8d8ff, 1.0); rim.position.set(-3, 2, -3); sc.add(rim);
    const cam = new THREE.PerspectiveCamera(22, CW / IH, .05, 100);
    const cv = document.createElement('canvas'); cv.width = COLS * CW + PAD * 2; cv.height = TOP + Math.ceil(list.length / COLS) * CH + 30; const x = cv.getContext('2d');
    x.fillStyle = '#18191c'; x.fillRect(0, 0, cv.width, cv.height); x.textAlign = 'center'; x.fillStyle = '#ece6d6'; x.font = '600 62px Georgia, serif'; if ('letterSpacing' in x) x.letterSpacing = '10px'; x.fillText('ДОСПЕХИ', cv.width / 2, 105); if ('letterSpacing' in x) x.letterSpacing = '0px';
    x.strokeStyle = '#6d6656'; x.lineWidth = 2; x.beginPath(); x.moveTo(cv.width / 2 - 360, 132); x.lineTo(cv.width / 2 + 360, 132); x.stroke();
    list.forEach((it, i) => {
      const obj = A.itemObject('armors', it); const g = new THREE.Group(); g.add(obj); g.rotation.y = .55; sc.add(g); g.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(g), c = box.getCenter(new V3()), sz = box.getSize(new V3());
      const dist = Math.max(sz.y * .5 * 1.08 / Math.tan(cam.fov * Math.PI / 360), sz.x * .5 * 1.1 / (Math.tan(cam.fov * Math.PI / 360) * cam.aspect));
      cam.position.set(c.x, c.y + sz.y * .05, c.z + dist + sz.z * .5); cam.lookAt(c); cam.updateProjectionMatrix(); R.setClearColor(0, 0); R.render(sc, cam); sc.remove(g);
      const col = i % COLS, row = Math.floor(i / COLS), ox = PAD + col * CW, oy = TOP + row * CH;
      const gr = x.createRadialGradient(ox + CW / 2, oy + IH * .5, 20, ox + CW / 2, oy + IH * .5, 300); gr.addColorStop(0, '#2a2c32'); gr.addColorStop(1, 'rgba(24,25,28,0)'); x.fillStyle = gr; x.fillRect(ox, oy, CW, IH);
      x.fillStyle = 'rgba(0,0,0,.55)'; x.beginPath(); x.ellipse(ox + CW / 2, oy + IH - 22, 90, 14, 0, 0, TAU); x.fill();
      x.drawImage(R.domElement, ox, oy); x.fillStyle = '#f4f4f2'; x.font = '500 26px Georgia, serif'; x.fillText(it.name, ox + CW / 2, oy + IH + 36);
    });
    return cv.toDataURL('image/png');
  });
  fs.writeFileSync('/home/user/-/previews/armor_catalog.png', Buffer.from(url.split(',')[1], 'base64'));
};
