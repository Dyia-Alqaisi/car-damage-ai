/* Mu'ayin inspection bay: a parametric point-cloud sedan that assembles, is scanned, and shows one
   outlined damage. The landing page scroll story drives the camera through five scenes.
   Loaded lazily (dynamic import) so the app screens never download three.js. */
import * as THREE from 'three'
import { ParametricGeometry } from 'three/examples/jsm/geometries/ParametricGeometry.js'

export interface StoryDom {
  story: HTMLElement; steps: HTMLElement[]; bars: HTMLElement[]
  finder: HTMLElement; flash: HTMLElement; pin: HTMLElement; est: HTMLElement; stamp: HTMLElement
  leader: SVGElement; leadPath: SVGPathElement; line1: HTMLElement
}
export interface SceneOptions { reduce: boolean; freezeT: number | null; freezeP: number | null }

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z)
const clamp01 = (x: number) => Math.max(0, Math.min(1, x))
const ease = (x: number) => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2

export function createScene(canvas: HTMLCanvasElement, dom: StoryDom, opts: SceneOptions) {
  const { reduce } = opts
  const small = innerWidth < 700
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  if (!renderer.getContext()) throw new Error('no webgl')
  renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2))
  renderer.setClearColor(0x071417, 1)
  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 60)
  let seed = 20261127
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296)

  /* ---- parametric body: side profile + plan taper + cabin tumblehome. +x is the front. ---- */
  const profile = new THREE.SplineCurve(([[-2.28, .5], [-2.24, .72], [-2.05, .82], [-1.55, .86], [-1.18, .93], [-.92, 1.16], [-.62, 1.36], [-.2, 1.42], [.35, 1.41], [.62, 1.33], [.92, 1.12], [1.16, .93], [1.6, .85], [2.02, .79], [2.24, .67], [2.3, .5]] as const).map(p => new THREE.Vector2(p[0], p[1])))
  const PTS = profile.getSpacedPoints(600)
  const roofY = (x: number) => {
    const i = PTS.findIndex(p => p.x >= x)
    if (i <= 0) return PTS[Math.max(0, i)].y
    const a = PTS[i - 1], b = PTS[i]
    return a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x)
  }
  const Y0 = .22, XMIN = -2.28, XMAX = 2.3
  const belt = (x: number) => Math.min(roofY(x), .9 + .02 * x)
  const halfW = (x: number) => { const t = Math.max(0, (Math.abs(x) - 1.5) / .8); return .88 * (1 - .34 * t * t) }
  const WHEELS = [1.36, -1.36], WR = .47, WY = .3
  type SurfOut = { x: number; y: number; z: number; part: number; cut: boolean }
  function surf(u: number, v: number, cut: boolean): SurfOut {
    const x = XMIN + u * (XMAX - XMIN), w = halfW(x), yb = belt(x), yt = Math.max(roofY(x), yb), cab = yt - yb > .05
    const wr = cab ? w * .72 : w, L1 = yb - Y0, L2 = cab ? Math.hypot(w - wr, yt - yb) : 0, L3 = 2 * wr, L4 = 2 * w
    const P = 2 * L1 + 2 * L2 + L3 + L4
    let d = v * P, y: number, z: number, part: number, wasCut = false
    if (d < L1) { z = w; y = Y0 + d; part = 0 }
    else if ((d -= L1) < L2) { const f = d / L2; z = w + (wr - w) * f; y = yb + (yt - yb) * f; part = 1 }
    else if ((d -= L2) < L3) { z = wr - d; y = yt; part = 2 }
    else if ((d -= L3) < L2) { const f = d / L2; z = -wr - (w - wr) * f; y = yt - (yt - yb) * f; part = 1 }
    else if ((d -= L2) < L1) { z = -w; y = yb - d; part = 0 }
    else { d -= L1; z = -w + d; y = Y0; part = 3 }
    if (part === 0 && y > yb - .06) z *= 1 - .05 * (y - (yb - .06)) / .06
    if (part === 0 || part === 3) for (const wx of WHEELS) {
      const dx = x - wx
      if (Math.abs(dx) < WR) { const top = WY + Math.sqrt(WR * WR - dx * dx); if (y < top) { if (cut) wasCut = true; y = top } }
    }
    return { x, y, z, part, cut: wasCut }
  }
  const disposables: { dispose(): void }[] = []
  const track = <T extends { dispose(): void }>(o: T) => { disposables.push(o); return o }

  // depth-only occluder hides the far side of the point cloud
  const occGeo = track(new ParametricGeometry((u: number, v: number, t: THREE.Vector3) => {
    const s = surf(u, v, false); t.set(s.x, s.y, s.z).multiplyScalar(.975); t.y += .01
  }, 220, 64))
  const occluder = new THREE.Mesh(occGeo, track(new THREE.MeshBasicMaterial({ colorWrite: false })))
  occluder.renderOrder = -1; scene.add(occluder)

  /* ---- points ---- */
  const N_BODY = small ? 22000 : 42000, N_WHEEL = small ? 1300 : 2200
  const total = N_BODY + 4 * N_WHEEL
  const pos = new Float32Array(total * 3), start = new Float32Array(total * 3), seedA = new Float32Array(total), kind = new Float32Array(total)
  let k = 0
  function push(x: number, y: number, z: number, kd: number) {
    pos.set([x, y, z], k * 3)
    const a = rnd() * Math.PI * 2, r = 4.5 + rnd() * 6, h = (rnd() - .3) * 4.5
    start.set([Math.cos(a) * r, h, Math.sin(a) * r], k * 3); seedA[k] = rnd(); kind[k] = kd; k++
  }
  while (k < N_BODY) {
    if (rnd() < .07) {
      const front = rnd() < .5, x = front ? XMAX - .02 : XMIN + .02, w = halfW(x), y = Y0 + rnd() * (roofY(x) - Y0)
      push(x, y, (rnd() * 2 - 1) * w, 0); continue
    }
    const o = surf(rnd(), rnd(), true)
    if (o.cut || o.part === 3) continue
    const x = o.x, glass = (o.part === 1 && x > -.86 && x < .96) || (o.part === 2 && ((x > .58 && x < 1.14) || (x > -1.16 && x < -.6)))
    push(o.x, o.y, o.z, glass ? 1 : 0)
  }
  for (const wx of WHEELS) for (const wz of [.78, -.78]) for (let i = 0; i < N_WHEEL; i++) {
    const a = rnd() * Math.PI * 2, t = rnd(); let r: number, dz: number
    if (t < .55) { r = .37; dz = (rnd() - .5) * .24 }
    else if (t < .8) { r = .22 + rnd() * .15; dz = Math.sign(wz) * .12 }
    else { r = rnd() * .22; dz = Math.sign(wz) * .13; const sp = Math.round(a / (Math.PI * 2 / 5)) * (Math.PI * 2 / 5); if (Math.abs(a - sp) > .12 && r > .07) continue }
    push(wx + Math.cos(a) * r, WY + Math.sin(a) * r, wz + dz, 2)
  }
  const count = k
  const geo = track(new THREE.BufferGeometry())
  geo.setAttribute('position', new THREE.BufferAttribute(pos.subarray(0, count * 3), 3))
  geo.setAttribute('aStart', new THREE.BufferAttribute(start.subarray(0, count * 3), 3))
  geo.setAttribute('aSeed', new THREE.BufferAttribute(seedA.subarray(0, count), 1))
  geo.setAttribute('aKind', new THREE.BufferAttribute(kind.subarray(0, count), 1))

  /* damage: irregular blob on the near rear door */
  const DC = new THREE.Vector2(-.36, .6), DR = .21
  const blobR = (a: number) => DR * (1 + .18 * Math.sin(3 * a + .4) + .1 * Math.sin(5 * a + 1.3) + .06 * Math.sin(7 * a + 2.1))
  const DMG3 = V(DC.x, DC.y, halfW(DC.x) + .02)
  const U = {
    uTime: { value: 0 }, uAssemble: { value: reduce ? 1 : 0 }, uScan: { value: -3.2 }, uDetect: { value: 0 }, uPulse: { value: 0 },
    uDoor: { value: 0 }, uPixel: { value: renderer.getPixelRatio() }, uDC: { value: DC }, uDR: { value: DR },
  }
  const mat = track(new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending,
    vertexShader: `
      attribute vec3 aStart; attribute float aSeed; attribute float aKind;
      uniform float uTime,uAssemble,uScan,uDetect,uPulse,uDoor,uPixel,uDR; uniform vec2 uDC;
      varying vec3 vCol; varying float vA;
      float blob(float a){ return uDR*(1.0+0.18*sin(3.0*a+0.4)+0.1*sin(5.0*a+1.3)+0.06*sin(7.0*a+2.1)); }
      void main(){
        float d = clamp(uAssemble*1.6 - aSeed*0.6, 0.0, 1.0); d = d*d*(3.0-2.0*d);
        vec3 sw = aStart; float ang = (1.0-d)*2.6*(0.5+aSeed);
        sw.xz = mat2(cos(ang),-sin(ang),sin(ang),cos(ang))*sw.xz;
        vec3 p = mix(sw, position, d);
        float sd = p.x - uScan;
        float line = exp(-pow(sd*7.0,2.0));
        float scanned = 1.0 - smoothstep(-0.03, 0.03, sd);
        vec2 q = position.xy - uDC; float r = length(q), a = atan(q.y,q.x);
        float near = step(0.55, position.z) * step(aKind, 0.5);
        float inside = near * (1.0 - smoothstep(blob(a)-0.012, blob(a)+0.012, r)) * uDetect;
        float rim = near * (1.0 - smoothstep(0.0, 0.022, abs(r - blob(a)))) * uDetect;
        float door = uDoor * near * step(-0.93, position.x) * step(position.x, 0.21) * step(0.25, position.y) * step(position.y, 0.9);
        vec3 base = mix(vec3(0.30,0.40,0.41), vec3(0.80,0.92,0.90), scanned);
        if (aKind > 0.5 && aKind < 1.5) base = mix(base, vec3(0.16,0.42,0.50), 0.7);
        if (aKind > 1.5) base *= 0.6;
        vec3 c = mix(base, vec3(0.31,0.85,0.81), door*0.25);
        c = mix(c, vec3(0.42,1.0,0.95), line);
        c = mix(c, vec3(0.95,0.64,0.23), inside*0.55);
        c = mix(c, vec3(1.0,0.72,0.3), rim);
        vCol = c;
        vA = (0.4 + 0.6*d) * (0.6 + 0.4*scanned) + line*0.55 + rim*(0.9 + uPulse) + inside*0.3 + door*0.3;
        vec4 mv = modelViewMatrix*vec4(p,1.0);
        gl_Position = projectionMatrix*mv;
        gl_PointSize = uPixel*(1.8 + line*2.6 + rim*(1.4 + 2.0*uPulse))*(7.0/-mv.z);
      }`,
    fragmentShader: `varying vec3 vCol; varying float vA;
      void main(){ vec2 c = gl_PointCoord-0.5; float r = length(c); if (r > 0.5) discard;
        gl_FragColor = vec4(vCol, vA*(1.0 - smoothstep(0.0, 0.5, r))); }`,
  }))
  scene.add(new THREE.Points(geo, mat))

  const contourPts: THREE.Vector3[] = []
  for (let i = 0; i <= 160; i++) { const a = i / 160 * Math.PI * 2, r = blobR(a), x = DC.x + Math.cos(a) * r, y = DC.y + Math.sin(a) * r; contourPts.push(V(x, y, halfW(x) + .012)) }
  const contourMat = track(new THREE.LineBasicMaterial({ color: 0xF2A33A, transparent: true, opacity: 0, depthWrite: false }))
  scene.add(new THREE.Line(track(new THREE.BufferGeometry().setFromPoints(contourPts)), contourMat))

  /* blueprint seams lit by the scan */
  const segs: number[] = []
  const add = (a: THREE.Vector3, b: THREE.Vector3) => segs.push(a.x, a.y, a.z, b.x, b.y, b.z)
  const poly = (arr: THREE.Vector3[]) => { for (let i = 0; i < arr.length - 1; i++) add(arr[i], arr[i + 1]) }
  for (const sgn of [1, -1]) {
    const zs = (x: number) => sgn * (halfW(x) + .006)
    for (const dx of [-.93, .21, 1.1]) poly([V(dx, Y0 + .04, zs(dx)), V(dx, belt(dx) - .01, zs(dx))])
    const beltL: THREE.Vector3[] = []; for (let x = -1.55; x <= 1.3; x += .05) beltL.push(V(x, belt(x), zs(x) * .97)); poly(beltL)
    const roofL: THREE.Vector3[] = []; for (let x = -.88; x <= .95; x += .04) roofL.push(V(x, roofY(x) - .005, sgn * halfW(x) * .72)); poly(roofL)
    for (const wx of WHEELS) { const arc: THREE.Vector3[] = []; for (let a = 0; a <= Math.PI; a += Math.PI / 32) arc.push(V(wx + Math.cos(a) * WR, WY + Math.sin(a) * WR, zs(wx + Math.cos(a) * WR))); poly(arc) }
    poly([V(2.2, .62, sgn * .52), V(2.12, .74, sgn * .66), V(1.95, .78, sgn * .74)])
    poly([V(-2.2, .66, sgn * .5), V(-2.12, .8, sgn * .62)])
  }
  for (const hx of [1.16, -1.18]) poly([V(hx, roofY(hx) + .005, -halfW(hx) * .95), V(hx, roofY(hx) + .005, halfW(hx) * .95)])
  const seamGeo = track(new THREE.BufferGeometry()); seamGeo.setAttribute('position', new THREE.Float32BufferAttribute(segs, 3))
  const seamMat = track(new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float uScan; varying float vS; varying float vL;
      void main(){ float sd = position.x - uScan; vS = 1.0 - smoothstep(-0.03, 0.03, sd); vL = exp(-pow(sd*6.0,2.0));
        gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uAssemble; varying float vS; varying float vL;
      void main(){ vec3 c = mix(vec3(0.2,0.42,0.43), vec3(0.6,0.96,0.92), vS); c = mix(c, vec3(0.7,1.0,0.97), vL);
        gl_FragColor = vec4(c, (0.25 + 0.65*vS + vL)*smoothstep(0.65, 1.0, uAssemble)); }`,
  }))
  scene.add(new THREE.LineSegments(seamGeo, seamMat))

  /* floor dot grid + calibration rings */
  const FN = small ? 5000 : 8000, fp = new Float32Array(FN * 3)
  for (let i = 0; i < FN; i++) { const r = Math.sqrt(rnd()) * 9, a = rnd() * Math.PI * 2; fp.set([Math.cos(a) * r, -.08, Math.sin(a) * r], i * 3) }
  const floorGeo = track(new THREE.BufferGeometry()); floorGeo.setAttribute('position', new THREE.BufferAttribute(fp, 3))
  scene.add(new THREE.Points(floorGeo, track(new THREE.PointsMaterial({ color: 0x1f5254, size: .02, transparent: true, opacity: .7, depthWrite: false }))))
  const ringMat = track(new THREE.MeshBasicMaterial({ color: 0x4fd8ce, transparent: true, opacity: .32 }))
  const ring = new THREE.Mesh(track(new THREE.RingGeometry(2.8, 2.82, 180).rotateX(-Math.PI / 2).translate(0, -.07, 0)), ringMat); scene.add(ring)
  const ring2Mat = track(ringMat.clone()); ring2Mat.opacity = .1
  const ring2 = new THREE.Mesh(track(new THREE.RingGeometry(3.7, 3.71, 180).rotateX(-Math.PI / 2).translate(0, -.07, 0)), ring2Mat); scene.add(ring2)
  const scanMat = track(new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uOn: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `varying vec2 vUv; uniform float uOn;
      void main(){ float e = smoothstep(0.0,0.15,vUv.y)*(1.0-smoothstep(0.75,1.0,vUv.y))*smoothstep(0.0,0.1,vUv.x)*(1.0-smoothstep(0.9,1.0,vUv.x));
        gl_FragColor = vec4(0.31,0.85,0.81, 0.2*e*(0.75+0.25*sin(vUv.y*140.0))*uOn); }`,
  }))
  const scanPlane = new THREE.Mesh(track(new THREE.PlaneGeometry(2.4, 2)), scanMat)
  scanPlane.rotation.y = Math.PI / 2; scanPlane.position.y = .72; scene.add(scanPlane)

  /* ---- camera choreography ---- */
  const CAMS: [THREE.Vector3, THREE.Vector3][] = [
    [V(5.6, 1.45, 3.9), V(0, .62, 0)],
    [V(.4, 2.0, 6.6), V(0, .62, 0)],
    [V(1.2, 1.25, 4.9), V(-.3, .6, .4)],
    [V(1.2, 1.1, 4.1), V(-.35, .6, .85)],
    [V(5.4, 3.1, 6.3), V(0, .45, 0)],
  ]
  const HERO: [THREE.Vector3, THREE.Vector3] = [V(4.9, 1.75, 5.6), V(.15, .6, 0)]
  const look = HERO[1].clone(); camera.position.copy(HERO[0])
  const { story, steps, bars, finder, flash, pin, est, stamp, leader, leadPath, line1 } = dom
  const storyP = () => { const r = story.getBoundingClientRect(); return clamp01(-r.top / (r.height - innerHeight)) }
  let lastStage = -2, flashed = false, detectT = -1, shift = 0
  const pulseAt = (now: number) => {
    if (detectT < 0 || reduce) return 0
    const e = now - detectT
    return e > 1.6 ? 0 : Math.abs(Math.sin(e / .8 * Math.PI))
  }
  function setStage(i: number) {
    // calm mode (reduced motion) shows the story as still panels; nothing to toggle
    if (i === lastStage || reduce) return
    lastStage = i
    steps.forEach((s, j) => { s.classList.toggle('on', j === i); s.setAttribute('aria-hidden', String(i >= 0 && j !== i)) })
    est.setAttribute('aria-hidden', String(i !== 3)); stamp.setAttribute('aria-hidden', String(i !== 4))
    finder.classList.toggle('on', i === 0)
    if (i === 0 && !flashed) { flash.classList.remove('go'); void flash.offsetWidth; flash.classList.add('go'); flashed = true }
    est.classList.toggle('on', i === 3); stamp.classList.toggle('on', i === 4)
  }
  const camGoal = new THREE.Vector3(), lookGoal = new THREE.Vector3(), up = V(0, 1, 0), sp = new THREE.Vector3()

  function frame(dt: number, t: number) {
    U.uTime.value = t
    const p = opts.freezeP !== null ? opts.freezeP : storyP(), inStory = !reduce && p > .001
    const sc = Math.min(1, scrollY / innerHeight)
    let stage = -1
    if (!inStory) {
      U.uAssemble.value = reduce ? 1 : Math.min(1, t / 1.2)
      const s = reduce ? 1 : clamp01((t - 1.2) / .8)
      U.uScan.value = -3.2 + 6.4 * ease(s); scanMat.uniforms.uOn.value = s > 0 && s < 1 ? 1 : 0
      const det = reduce ? 1 : clamp01((t - 2.0) / .3); if (det > 0 && detectT < 0) detectT = t
      U.uDetect.value = det; U.uDoor.value = 0
      const sway = reduce ? 0 : .052 * Math.sin(t * 2 * Math.PI / 12)
      camGoal.copy(HERO[0]).applyAxisAngle(up, sway); camGoal.y += sc * .5; lookGoal.copy(HERO[1])
      setStage(-1)
    } else {
      U.uAssemble.value = 1
      const seg = p * 5; stage = Math.min(4, Math.floor(seg)); const f = seg - stage
      const a = CAMS[stage], b = CAMS[Math.min(4, stage + 1)]
      const m = ease(clamp01((f - .65) / .35))
      camGoal.copy(a[0]).lerp(b[0], m); lookGoal.copy(a[1]).lerp(b[1], m)
      const s = clamp01((p - .22) / .16)
      U.uScan.value = -3.2 + 6.4 * ease(s); scanMat.uniforms.uOn.value = s > .01 && s < .99 ? 1 : 0
      const det = clamp01((p - .4) / .03); if (det > 0 && detectT < 0) detectT = t; if (det === 0) detectT = -1
      U.uDetect.value = det; U.uDoor.value = clamp01((p - .42) / .04) * (1 - clamp01((p - .78) / .06))
      setStage(stage)
      bars.forEach((bb, j) => { bb.style.transform = `scaleX(${clamp01(seg - j)})` })
    }
    U.uPulse.value = pulseAt(t)
    contourMat.opacity = U.uDetect.value * (.75 + .25 * U.uPulse.value)
    scanPlane.position.x = U.uScan.value
    ring.rotation.y = t * .05; ring2.rotation.y = -t * .03
    const k1 = opts.freezeT !== null ? 1 : 1 - Math.exp(-3.4 * dt)
    camera.position.lerp(camGoal, k1); look.lerp(lookGoal, k1); camera.lookAt(look)
    // car in columns 5-12 (mirrored in Arabic); lifted into the top half on phones
    const rtl = document.documentElement.dir === 'rtl', wide = innerWidth > 900
    let sg = wide ? (stage === 3 ? .24 : .19) : 0; if (rtl) sg = -sg
    shift += (sg - shift) * k1
    const vy = wide ? 0 : innerHeight * (stage >= 0 ? .2 : .22)
    camera.setViewOffset(innerWidth, innerHeight, -innerWidth * shift, vy, innerWidth, innerHeight)
    sp.copy(DMG3).project(camera)
    const px = (sp.x * .5 + .5) * innerWidth, py = (-sp.y * .5 + .5) * innerHeight
    pin.style.transform = `translate(${px}px, ${py}px)`
    pin.classList.toggle('on', inStory ? p > .41 && p < .79 : U.uDetect.value > .9 && sc < .5)
    const showLead = stage === 3
    leader.classList.toggle('on', showLead)
    if (showLead) {
      const r = line1.getBoundingClientRect(), tx = rtl ? r.right - 4 : r.left + 4, ty = r.top + r.height / 2
      leadPath.setAttribute('d', `M${px} ${py} C ${(px + tx) / 2} ${py}, ${(px + tx) / 2} ${ty}, ${tx} ${ty}`)
    }
    canvas.style.opacity = opts.freezeP !== null ? '1' : String(1 - clamp01((scrollY - story.offsetTop - story.offsetHeight + innerHeight * .6) / (innerHeight * .5)))
    renderer.render(scene, camera)
  }

  function resize() {
    const w = innerWidth, h = innerHeight
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w < 700 ? 48 : 34; camera.updateProjectionMatrix()
  }
  addEventListener('resize', resize); resize()
  const onScroll = () => { if (canvas.style.opacity === '0' && scrollY < story.offsetTop + story.offsetHeight) canvas.style.opacity = '1' }
  if (opts.freezeT !== null) {
    for (let i = 0; i < 3; i++) frame(1 / 30, opts.freezeT)
  } else {
    const clock = new THREE.Clock()
    renderer.setAnimationLoop(() => {
      const dt = Math.min(clock.getDelta(), .05)
      if (document.hidden || canvas.style.opacity === '0') return
      frame(dt, clock.elapsedTime)
    })
    addEventListener('scroll', onScroll, { passive: true })
  }
  return {
    dispose() {
      renderer.setAnimationLoop(null)
      removeEventListener('resize', resize); removeEventListener('scroll', onScroll)
      disposables.forEach(d => d.dispose())
      renderer.dispose(); renderer.forceContextLoss()
    },
  }
}
