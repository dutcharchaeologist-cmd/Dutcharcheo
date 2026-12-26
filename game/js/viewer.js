// A small 3D picture inside a panel: one thing in its own light that you can turn round. It borrows the renderer of the game:
// it draws in a corner of the big canvas, copies that to its own small canvas, and then the game draws over it.
import * as THREE from '../vendor/three.module.min.js';

export class Viewer {
  /** canvas = where the picture goes (its CSS size counts). o: fov, ratio = pixels per CSS pixel */
  constructor(canvas, o = {}) {
    Object.assign(this, { canvas, fov: 24, ratio: 2, back: '#241d18', spin: .35, yaw: -.35, pitch: .12, zoom: 1, vy: 0, held: false }, o); this.g = canvas.getContext('2d'); this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(this.fov, 1, .02, 60); this.pivot = new THREE.Group(); this.scene.add(this.pivot);
    const key = this.key = new THREE.DirectionalLight('#fff3df', 3.4), fill = new THREE.DirectionalLight('#cfe0f5', 1.1), rim = new THREE.DirectionalLight('#ffe2b8', 1.6); key.position.set(-2.2, 3, 3); fill.position.set(3, .6, 2.4); rim.position.set(.6, 2, -3); this.scene.add(key, fill, rim, new THREE.HemisphereLight('#f2f0ea', '#6b5a48', .75));
    for (const [e, f] of [['pointerdown', q => { this.held = { x: q.clientX, y: q.clientY }; canvas.setPointerCapture(q.pointerId); }], ['pointermove', q => { if (!this.held) return; const dx = q.clientX - this.held.x, dy = q.clientY - this.held.y; this.held = { x: q.clientX, y: q.clientY }; this.yaw += dx * .011; this.vy = dx * .011 * 40; this.pitch = Math.max(-1.35, Math.min(1.35, this.pitch + dy * .009)); this.spin = 0; }], ['pointerup', () => { this.held = false; }], ['pointercancel', () => { this.held = false; }], ['wheel', q => { q.preventDefault(); this.zoom = Math.max(.7, Math.min(3.2, this.zoom * Math.exp(-q.deltaY * .0012))); }]]) canvas.addEventListener(e, f, { passive: false });
    canvas.style.touchAction = 'none';
  }
  /** Puts something in the picture and stands back far enough to see all of it. fit = how much of the height it may fill. */
  show(o, fit = .82) {
    this.pivot.clear(); this.thing = o; if (!o) return this; o.traverse(m => m.layers.enable(0)); const b = new THREE.Box3().setFromObject(o), c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); o.position.sub(c); this.pivot.add(o); this.size = Math.max(s.y, Math.hypot(s.x, s.z) * .94); this.fit = fit; return this;
  }
  /** Draws one frame. R = the renderer of the game, env = its reflections. */
  draw(dt, R, env, light = 1) {
    const c = this.canvas; if (!this.thing || !c.isConnected) return; const w = Math.max(2, Math.round(c.clientWidth * this.ratio)), h = Math.max(2, Math.round(c.clientHeight * this.ratio)), full = R.getDrawingBufferSize(new THREE.Vector2()), k = Math.min(1, full.x / w, full.y / h), W = Math.floor(w * k), H = Math.floor(h * k); if (W < 2 || H < 2) return; if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
    if (!this.held) { this.yaw += (this.spin + this.vy) * dt; this.vy *= Math.exp(-dt * 3); } this.pivot.rotation.set(this.pitch, this.yaw, 0, 'XYZ'); const cam = this.cam; cam.aspect = W / H; const t = Math.tan(cam.fov * Math.PI / 360), d = this.size / 2 / (this.fit * t * Math.min(1, cam.aspect)); cam.position.set(0, 0, d / this.zoom + this.size * .2); cam.updateProjectionMatrix(); this.scene.environment = env || null; this.scene.environmentIntensity = .8 * light; this.before?.(dt);
    this.shot(R, this.scene, cam, W, H, full); this.g.clearRect(0, 0, W, H); this.g.drawImage(R.domElement, 0, full.y - H, W, H, 0, 0, W, H);
  }
  /** Renders into the lower left corner of the big canvas and leaves the renderer as it was. */
  shot(R, scene, cam, W, H, full) {
    const pr = R.getPixelRatio(), old = [R.getRenderTarget(), R.autoClear, R.toneMapping, R.toneMappingExposure, R.getClearColor(new THREE.Color()), R.getClearAlpha(), R.shadowMap.autoUpdate], v = R.getViewport(new THREE.Vector4());
    R.setRenderTarget(null); R.autoClear = false; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = this.exposure || 1.05; R.setViewport(0, 0, W / pr, H / pr); R.setScissor(0, 0, W / pr, H / pr); R.setScissorTest(true); R.setClearColor(this.back || '#000000', this.back ? 1 : 0); R.clear(true, true, true); R.render(scene, cam); R.setScissorTest(false); R.setViewport(v);
    R.setRenderTarget(old[0]); R.autoClear = old[1]; R.toneMapping = old[2]; R.toneMappingExposure = old[3]; R.setClearColor(old[4], old[5]);
  }
}
