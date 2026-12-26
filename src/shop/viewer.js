// The 3D view both pages draw: shop/viewer.html (a file in a browser) and shop/widget.html (inline in the chat).
// shopView(el, ui, D, THREE, OrbitControls): el holds the canvas and sets its size; ui holds the panel.
// D: {meshes: [{v, f}], scenes: [{name, note, bodies: [{name, color, ghost, hidden, mesh, joint?}], views, start}]}.
// joint: {name, unit, lo, hi, turns, along, point}: a slider under the body's row turns it about, or slides it along, `along`.
// One tab per scene. The camera is the viewer's: switching tabs swaps the model and keeps angle, distance and pan.
function shopView(el, ui, D, THREE, OrbitControls) {
  const W = () => el.clientWidth || innerWidth, H = () => el.clientHeight || innerHeight;
  const r = new THREE.WebGLRenderer({antialias: true}); r.setPixelRatio(devicePixelRatio); r.setSize(W(), H());
  el.prepend(r.domElement);
  const cam = new THREE.PerspectiveCamera(35, W() / H(), 0.1, 5000); cam.up.set(0, 0, 1);
  const ctl = new OrbitControls(cam, r.domElement); ctl.enableDamping = true; ctl.listenToKeyEvents?.(window);
  // Rotation is ours: OrbitControls stops at straight above and below. Here the tilt carries on over, upside down.
  // The camera's up turns with it; OrbitControls keeps zoom and pan.
  ctl.enableRotate = false;
  const Z = new THREE.Vector3(0, 0, 1), spin = {x: 0, y: 0}, down = new Map();
  let way = 1;
  r.domElement.addEventListener('pointerdown', e => {
    const turns = e.button === 0 && !(e.shiftKey || e.ctrlKey || e.metaKey);
    down.set(e.pointerId, {x: e.clientX, y: e.clientY, turns});
    way = cam.matrix.elements[6] < -1e-3 ? -1 : 1;  // upside down: the spin reverses, so the part still follows the drag
  });
  addEventListener('pointermove', e => {
    const p = down.get(e.pointerId); if (!p) return;
    const k = 2 * Math.PI / H();
    if (p.turns && down.size === 1) { spin.x -= way * k * (e.clientX - p.x); spin.y -= k * (e.clientY - p.y); }
    p.x = e.clientX; p.y = e.clientY;
  });
  const lift = e => down.delete(e.pointerId);
  addEventListener('pointerup', lift); addEventListener('pointercancel', lift);
  function turn() {
    const dx = spin.x * ctl.dampingFactor, dy = spin.y * ctl.dampingFactor;
    spin.x -= dx; spin.y -= dy;
    if (Math.abs(dx) + Math.abs(dy) < 1e-6) return;
    cam.updateMatrix();
    const right = new THREE.Vector3().setFromMatrixColumn(cam.matrix, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrix, 1);
    const q = new THREE.Quaternion().setFromAxisAngle(Z, dx).multiply(new THREE.Quaternion().setFromAxisAngle(right, dy));
    cam.position.sub(ctl.target).applyQuaternion(q).add(ctl.target);
    cam.up.copy(up.applyQuaternion(q));
    cam.lookAt(ctl.target);
  }
  const raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
  const geoms = D.meshes.map(m => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(raw(m.v)), 3));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(raw(m.f)), 1));
    const ng = g.toNonIndexed(); ng.computeVertexNormals();
    return [ng, new THREE.EdgesGeometry(ng, 25)];
  });
  const ghost = (M, on) => { M.material.transparent = on; M.material.opacity = on ? 0.35 : 1; M.material.depthWrite = !on; M.material.needsUpdate = true; };
  const $ = id => ui.querySelector('#' + id), tabs = $('tabs'), rows = $('bodies'), vd = $('views'), note = $('note');
  // The panel drags by its title bar and folds (button or h key) to its button, which stays put and names the tab.
  const hd = $('hd'), tog = $('tog');
  let cur = '', at = null;  // at: where it was dragged
  const place = (x, y) => {
    ui.style.left = Math.max(0, Math.min(x, W() - ui.offsetWidth)) + 'px';
    ui.style.top = Math.max(0, Math.min(y, H() - ui.offsetHeight)) + 'px';
  };
  const label = () => { const min = ui.classList.contains('min'); tog.textContent = min ? '☰ ' + cur : '– hide'; tog.title = min ? 'show the panel (h)' : 'hide the panel (h)'; };
  const fold = () => {
    ui.classList.toggle('min');
    if (at) place(...at);
    label();
  };
  tog.onclick = fold;
  addEventListener('keydown', e => { if (e.key === 'h' && !e.ctrlKey && !e.metaKey && !e.altKey && !/^(TEXTAREA|SELECT)$/.test(e.target.tagName) && e.target.type !== 'text') fold(); });
  hd.addEventListener('pointerdown', e => {
    if (e.button !== 0 || e.target.closest('button') || ui.classList.contains('min')) return;
    e.preventDefault(); hd.setPointerCapture(e.pointerId);
    const ox = e.clientX - ui.offsetLeft, oy = e.clientY - ui.offsetTop;
    const mv = e => place(e.clientX - ox, e.clientY - oy);
    const up = () => { hd.removeEventListener('pointermove', mv); hd.removeEventListener('pointerup', up); hd.removeEventListener('pointercancel', up); at = [ui.offsetLeft, ui.offsetTop]; };
    hd.addEventListener('pointermove', mv); hd.addEventListener('pointerup', up); hd.addEventListener('pointercancel', up);
  });
  function slider(m, j) {
    const td = rows.insertRow().insertCell(); td.colSpan = 3;
    const s = document.createElement('input'), said = document.createElement('span');
    s.type = 'range'; s.min = j.lo; s.max = j.hi; s.step = (j.hi - j.lo) / 200; s.value = 0; s.title = j.name; said.className = 'c';
    td.append(s, said);
    const along = new THREE.Vector3(...j.along).normalize(), point = new THREE.Vector3(...j.point);
    s.oninput = () => {
      const v = +s.value;
      if (j.turns) { m.quaternion.setFromAxisAngle(along, v * Math.PI / 180); m.position.copy(point).sub(point.clone().applyQuaternion(m.quaternion)); }
      else m.position.copy(along).multiplyScalar(v);
      said.textContent = ` ${j.name} ${v.toFixed(1)}${j.unit}`;
    };
    s.addEventListener('keydown', e => { if (e.key.startsWith('Arrow')) e.stopPropagation(); });  // the arrows move the slider, not the view
    s.oninput();
  }
  let scene, mid, meshes = [];
  function show(S, tab) {
    [...tabs.children].forEach(t => t.classList.toggle('on', t === tab));
    cur = S.name; label();
    scene = new THREE.Scene(); scene.background = new THREE.Color('#1e2228');
    scene.add(new THREE.HemisphereLight('#ffffff', '#30343c', 1.6));
    const dl = new THREE.DirectionalLight('#ffffff', 1.4); dl.position.set(-40, -60, 80); scene.add(dl);
    const dl2 = new THREE.DirectionalLight('#ffffff', 0.6); dl2.position.set(50, 60, -30); scene.add(dl2);
    const box = new THREE.Box3(); meshes = [];
    while (rows.rows.length > 1) rows.deleteRow(1);
    for (const b of S.bodies) {
      const [ng, eg] = geoms[b.mesh];
      const m = new THREE.Mesh(ng, new THREE.MeshStandardMaterial({color: b.color, roughness: 0.75, metalness: 0, side: THREE.DoubleSide, flatShading: true}));
      m.add(new THREE.LineSegments(eg, new THREE.LineBasicMaterial({color: '#15181d'})));
      scene.add(m); box.expandByObject(m); meshes.push(m);
      const tr = rows.insertRow();
      tr.innerHTML = `<td><span class="sw" style="background:${b.color}"></span>${b.name}</td><td><input type="checkbox" checked></td><td><input type="checkbox"></td>`;
      const [shown, see] = tr.querySelectorAll('input');
      shown.onchange = () => m.visible = shown.checked;
      see.onchange = () => ghost(m, see.checked);
      if (b.ghost) { see.checked = true; ghost(m, true); }
      if (b.hidden) { shown.checked = false; m.visible = false; }
      if (b.joint) slider(m, b.joint);
    }
    const R = box.getSize(new THREE.Vector3()).length(), c = box.getCenter(new THREE.Vector3());
    scene.add(new THREE.AxesHelper(Math.max(8, R / 8)));
    note.textContent = S.note || '';
    const move = mid && c.clone().sub(mid); mid = c;  // from the last model's middle to this one's
    vd.replaceChildren();
    for (const [name, [t, p]] of Object.entries({whole: [[c.x, c.y, c.z], [c.x - R, c.y - 1.2 * R, c.z + 0.8 * R]], ...S.views})) {
      const btn = document.createElement('button'); btn.textContent = name; vd.appendChild(btn);
      btn.onclick = () => { spin.x = spin.y = 0; cam.up.copy(Z); ctl.target.set(...t); cam.position.set(...p); ctl.update(); };
    }
    if (move) { cam.position.add(move); ctl.target.add(move); ctl.update(); }
    else { vd.firstChild.onclick(); if (S.start) [...vd.children].find(b => b.textContent === S.start)?.onclick(); }
  }
  D.scenes.forEach((S, i) => {
    const t = document.createElement('button'); t.textContent = S.name; t.onclick = () => show(S, t); tabs.appendChild(t);
  });
  tabs.style.display = D.scenes.length > 1 ? '' : 'none';
  tabs.firstChild.onclick();
  // double-click a part: it becomes the point the view turns about
  const ray = new THREE.Raycaster(), px = new THREE.Vector2();
  r.domElement.addEventListener('dblclick', e => {
    const b = r.domElement.getBoundingClientRect();
    px.set((e.clientX - b.left) / b.width * 2 - 1, -(e.clientY - b.top) / b.height * 2 + 1);
    ray.setFromCamera(px, cam);
    const hit = ray.intersectObjects(meshes.filter(m => m.visible), false)[0];
    if (hit) { cam.position.add(hit.point.clone().sub(ctl.target)); ctl.target.copy(hit.point); ctl.update(); }
  });
  new ResizeObserver(() => { cam.aspect = W() / H(); cam.updateProjectionMatrix(); r.setSize(W(), H()); if (at) place(...at); }).observe(el);
  (function loop() { requestAnimationFrame(loop); turn(); ctl.update(); r.render(scene, cam); })();
}
