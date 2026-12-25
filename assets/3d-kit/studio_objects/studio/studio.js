// Dark grey photo studio: backdrop, soft key light, rim lights, reflections, and the camera lens (depth of field, film look).
import * as T from 'three'
export const W = 1080, H = 1920

const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }

// soft boxes that only exist in reflections. This is what makes metal look like metal
function softboxes(renderer) {
  const s = new T.Scene(), box = (w, h, x, y, z, k, tint = 0xffffff) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(tint).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m)
  }
  s.background = new T.Color(0.022, 0.023, 0.026)
  box(7, 4, -3, 8, 4, 7)                       // big key box above, left
  box(1.3, 9, -9, 2, -1, 7, 0xe8f0ff)          // tall strip left
  box(1.6, 9, 8, 3, -5, 15, 0xdfeaff)          // rim strip right, behind
  box(1.2, 8, -6, 3, -8, 9, 0xfff1e2)          // rim strip left, behind
  box(5, 3, 5, 0, 9, .55)                      // weak fill in front
  const g = new T.PMREMGenerator(renderer), t = g.fromScene(s, .02).texture; g.dispose(); return t
}

export function makeStudio(canvas, scale = 1) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(1); renderer.setSize(W * scale, H * scale, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap
  const scene = new T.Scene(); scene.background = new T.Color(0x0c0d0f); scene.environment = softboxes(renderer); scene.environmentIntensity = .8

  // seamless backdrop: floor that curves up into the wall
  const pts = [], R = 5, back = -9; for (let z = 14; z > back + R; z -= 1) pts.push([z, 0]); for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI / 2; pts.push([back + R - Math.sin(a) * R, R - Math.cos(a) * R]) } for (let y = R + 1; y < 26; y += 2) pts.push([back, y])
  const pos = [], idx = []; pts.forEach(([z, y], i) => { pos.push(-26, y, z, 26, y, z); if (i) { const k = i * 2; idx.push(k - 2, k - 1, k, k - 1, k + 1, k) } })
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals()
  const wall = new T.Mesh(g, new T.MeshStandardMaterial({ color: 0x26282b, roughness: .8, metalness: 0, envMapIntensity: .25, side: T.DoubleSide })); wall.receiveShadow = true; scene.add(wall)

  const spot = (color, power, x, y, z, angle, shadow) => {
    const l = new T.SpotLight(color, power, 0, angle, .9, 2); l.position.set(x, y, z); scene.add(l, l.target)
    if (shadow) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 7; l.shadow.bias = -.0004; l.shadow.normalBias = .02; l.shadow.camera.near = 3; l.shadow.camera.far = 24 }
    return l
  }
  const key = spot(0xfff4e8, 620, -4.2, 8.5, 6, .5, true)      // soft key, upper left
  const rim = spot(0xcfe0ff, 620, 5, 5.5, -5.5, .6)            // cool rim, behind right
  const rim2 = spot(0xffe6cf, 260, -5.5, 4, -5, .6)            // faint warm rim, behind left
  const glow = spot(0xffffff, 330, 0, 9, 1, .5); glow.target.position.set(0, 3.2, -9)     // pool of light on the wall behind the object

  // lens: the scene goes into a picture with depth, then one pass adds blur, tone, vignette and a little grain
  const RT = new T.WebGLRenderTarget(W * scale, H * scale, { type: T.HalfFloatType, samples: 4 }); RT.depthTexture = new T.DepthTexture(W * scale, H * scale, T.FloatType)
  const U = { map: { value: RT.texture }, dep: { value: RT.depthTexture }, near: { value: .1 }, far: { value: 60 }, focus: { value: 6 }, ap: { value: 1 }, px: { value: new T.Vector2(1 / W / scale, 1 / H / scale) }, s: { value: scale }, seed: { value: 0 }, expo: { value: 1 }, flash: { value: 0 } }
  const lens = new T.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `
    varying vec2 v; uniform sampler2D map,dep; uniform float near,far,focus,ap,s,seed,expo,flash; uniform vec2 px;
    float Z(vec2 u){float d=texture2D(dep,u).r;return near*far/(far-d*(far-near));}
    float C(float z){return clamp((z-focus)/z*ap*34.,-15.,15.);}
    vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
    void main(){ float z=Z(v),c=C(z); vec3 col=min(texture2D(map,v).rgb,vec3(6.)); float w=1.; float a0=h(gl_FragCoord.xy)*6.2832;
      for(int i=1;i<=26;i++){ float r=sqrt(float(i)/26.)*15.,a=float(i)*2.39996+a0*.35; vec2 u=v+vec2(cos(a),sin(a))*r*s*px; float zi=Z(u),ci=C(zi);
        float reach=zi<z-.02?abs(ci):min(abs(ci),abs(c)); float k=smoothstep(r-1.6,r+.4,reach); if(k>0.){col+=min(texture2D(map,u).rgb,vec3(6.))*k;w+=k;} }
      col=col/w*expo; vec2 q=v-.5; col*=1.-.62*smoothstep(.22,.86,length(q*vec2(.92,1.))); col=aces(col*.92); 
      col=mix(col*12.92,1.055*pow(max(col,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,col)); col+=(h(gl_FragCoord.xy+7.)-.5)*.016+flash; gl_FragColor=vec4(col,1.);}` })
  const full = new T.Scene(), flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); full.add(new T.Mesh(new T.PlaneGeometry(2, 2), lens))
  const camera = new T.PerspectiveCamera(26, W / H, .1, 60); U.near.value = .1

  // camera move: slow push-in or orbit. az/el in degrees, d = distance, at = point it looks at, rise = where that point sits in the frame (0 = middle, .2 = higher)
  function look({ from, to = {}, at = [0, 1, 0], rise = .1, focus, blur = 1, expo = 1, edge = 1 }, k) {
    rim.intensity = 620 * edge; rim2.intensity = 260 * edge
    const b = { ...from, ...to }, e = k * .82 + smooth(0, 1, k) * .18, m = n => (from[n] ?? 0) + ((b[n] ?? 0) - (from[n] ?? 0)) * e
    const az = m('az') * Math.PI / 180, el = m('el') * Math.PI / 180, d = m('d'), p = new T.Vector3(...at)
    camera.position.set(p.x + Math.sin(az) * Math.cos(el) * d, p.y + Math.sin(el) * d, p.z + Math.cos(az) * Math.cos(el) * d); camera.lookAt(p); camera.rotateZ(m('roll') * Math.PI / 180)
    camera.setViewOffset(W, H, 0, rise * H, W, H); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); key.target.position.copy(p); rim.target.position.copy(p); rim2.target.position.copy(p)
    const f = focus ? new T.Vector3(...focus) : p; U.focus.value = -f.clone().applyMatrix4(camera.matrixWorldInverse).z; U.ap.value = blur; U.expo.value = expo
  }
  function draw(seed = 0) { U.seed.value = seed % 97; renderer.setRenderTarget(RT); renderer.render(scene, camera); renderer.setRenderTarget(null); renderer.render(full, flat) }
  return { scene, camera, renderer, look, draw, wall, lights: { key, rim, rim2, glow }, U }
}
export { smooth }
