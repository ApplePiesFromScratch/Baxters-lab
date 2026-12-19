"""Build index.html: three.js geocentric machinery viewer.
Earth at centre; deferent/epicycle arms drawn as rings+spokes; planet tracer
leaves its retrograde loop; rung buttons grow the tower. Data embedded from
results.json (viz coefficients). VR-ready: WebXR button via three.js
VRButton pattern mirrored from Baxters-lab/vr (see README S12 steps)."""
import json

def main():
    r = json.load(open("results.json"))
    viz = r["viz"]
    # keep viz light: cap tower terms by amplitude
    def cap(d, n=14):
        pairs = sorted(zip(d["freqs"], d["coef"]), key=lambda x: -(x[1][0]**2+x[1][1]**2))[:n]
        pairs.sort(key=lambda x: x[0])
        return {"freqs": [p[0] for p in pairs], "coef": [p[1] for p in pairs]}
    data = {}
    for p, v in viz.items():
        data[p] = {"rung0": cap(v["rungs"]["rung0"]), "rung1": cap(v["rungs"]["rung1"]),
                   "rung2": cap(v["rungs"]["rung2"]), "towerK3": cap(v["towerK3"]), "towerK6": cap(v["towerK6"])}
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    open("index.html", "w").write(html)
    print("index.html written", len(html))

TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Geocentric, Over-Engineered</title>
<style>body{margin:0;background:#05070f;color:#dfe7ff;font-family:system-ui}
#hud{position:fixed;top:10px;left:10px;background:rgba(10,14,30,.85);padding:12px;border-radius:10px;max-width:340px}
button{margin:2px;padding:6px 10px;border-radius:6px;border:1px solid #4a5a8a;background:#16204a;color:#dfe7ff;cursor:pointer}
button.on{background:#c99700;color:#111}
#debt{font-size:13px;line-height:1.5;margin-top:8px}
h2{margin:0 0 6px;font-size:17px}.small{font-size:11px;color:#9db1e8}</style></head>
<body><div id="hud"><h2>Geocentric, Over-Engineered</h2>
<div class="small">Earth at centre. The debt is paid in epicycles. Pick a planet, grow the tower, watch retrograde appear as machinery.</div>
<div id="planets"></div><div id="rungs"></div><div id="debt"></div></div>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { VRButton } from 'three/addons/webxr/VRButton.js';
const DATA = __DATA__;
const RUNGS = ["rung0","rung1","rung2","towerK3","towerK6"];
const LABELS = {rung0:"Rung 0 · deferent only",rung1:"Rung 1 · + epicycle",rung2:"Rung 2 · + eccentric",towerK3:"Tower K=3",towerK6:"Tower K=6"};
let planet = "Mars", rung = "rung1";
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, .1, 500);
cam.position.set(0, 14, 26); cam.lookAt(0,0,0);
const ren = new THREE.WebGLRenderer({antialias:true});
ren.setSize(innerWidth, innerHeight); ren.xr.enabled = true;
document.body.appendChild(ren.domElement);
document.body.appendChild(VRButton.createButton(ren));
const earth = new THREE.Mesh(new THREE.SphereGeometry(.45,24,24), new THREE.MeshBasicMaterial({color:0x4da6ff}));
scene.add(earth);
const dot = new THREE.Mesh(new THREE.SphereGeometry(.22,20,20), new THREE.MeshBasicMaterial({color:0xffb84d}));
scene.add(dot);
let mech = new THREE.Group(); scene.add(mech);
let trailPts = [], trail = null;
const SCALE = 3.2;
function buildMech(){
  scene.remove(mech); mech = new THREE.Group(); scene.add(mech);
  const d = DATA[planet][rung];
  d.freqs.forEach((f,i)=>{
    const [re,im] = d.coef[i]; const R = Math.hypot(re,im)*SCALE;
    if (R < .05) return;
    const ring = new THREE.Mesh(new THREE.RingGeometry(R-.015,R+.015,96),
      new THREE.MeshBasicMaterial({color: i==0?0x7fa8ff:0xffd27f, side:THREE.DoubleSide, transparent:true, opacity:.55}));
    ring.rotation.x = -Math.PI/2; mech.add(ring);
    const spoke = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(R,0,0)]),
      new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:.7}));
    spoke.name = "spoke"+i; mech.add(spoke);
  });
  trailPts = [];
  if (trail) scene.remove(trail);
  const n = d.freqs.length;
  document.getElementById('debt').innerHTML =
    `<b>${planet}</b> · ${LABELS[rung]}<br>circles drawn: ${n} (largest by amplitude)<br>` +
    `<span class="small">Each circle: radius + phase + rate = 3 parameters of debt.<br>The heliocentric bill for this planet: 6 parameters, total.</span>`;
}
function posAt(t){
  const d = DATA[planet][rung]; let x=0,y=0;
  d.freqs.forEach((f,i)=>{ const [re,im]=d.coef[i];
    const c=Math.cos(f*t), s=Math.sin(f*t);
    x += re*c - im*s; y += re*s + im*c;
    const sp = mech.getObjectByName("spoke"+i);
    if (sp){ const R=Math.hypot(re,im)*SCALE; const ph=Math.atan2(im,re)+f*t;
      sp.geometry.setFromPoints([new THREE.Vector3(), new THREE.Vector3(R*Math.cos(ph),0,-R*Math.sin(ph))]); }
  });
  return new THREE.Vector3(x*SCALE, 0, -y*SCALE);
}
const pb = document.getElementById('planets'), rb = document.getElementById('rungs');
Object.keys(DATA).forEach(p=>{ const b=document.createElement('button'); b.textContent=p;
  b.onclick=()=>{planet=p; buildMech(); mark();}; b.dataset.k=p; pb.appendChild(b); });
RUNGS.forEach(r=>{ const b=document.createElement('button'); b.textContent=LABELS[r];
  b.onclick=()=>{rung=r; buildMech(); mark();}; b.dataset.k=r; rb.appendChild(b); });
function mark(){ document.querySelectorAll('#planets button').forEach(b=>b.className=b.dataset.k==planet?'on':'');
  document.querySelectorAll('#rungs button').forEach(b=>b.className=b.dataset.k==rung?'on':''); }
buildMech(); mark();
let t = 0;
ren.setAnimationLoop(()=>{ t += 1.2; const p = posAt(t); dot.position.copy(p);
  trailPts.push(p.clone()); if (trailPts.length>900) trailPts.shift();
  if (trail) scene.remove(trail);
  trail = new THREE.Line(new THREE.BufferGeometry().setFromPoints(trailPts),
    new THREE.LineBasicMaterial({color:0xff8c42, transparent:true, opacity:.85}));
  scene.add(trail);
  const ang = t*0.0006; cam.position.set(26*Math.sin(ang), 14, 26*Math.cos(ang)); cam.lookAt(0,0,0);
  ren.render(scene, cam); });
</script></body></html>"""

if __name__ == "__main__":
    main()
