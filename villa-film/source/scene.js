import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ------------------------------------------------------------------ utils */
function rng(seed){ let a=seed>>>0; return ()=>{ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }
const R = rng(20251119);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
const lerp=(a,b,t)=>a+(b-a)*t;
function canvasTex(w,h,fn,opts={}){ const c=document.createElement('canvas'); c.width=w;c.height=h; const g=c.getContext('2d'); fn(g,w,h,c); const t=new THREE.CanvasTexture(c); t.anisotropy=8; if(opts.srgb!==false) t.colorSpace=THREE.SRGBColorSpace; if(opts.repeat){t.wrapS=t.wrapT=THREE.RepeatWrapping;} return t; }
const WARM = new THREE.Color(1.0,0.66,0.33);
const WARM_SOFT = new THREE.Color(1.0,0.74,0.45);

/* --------------------------------------------------------------- textures */
const plasterTex = canvasTex(1024,1024,(g,w,h)=>{
  g.fillStyle='#d9c8aa'; g.fillRect(0,0,w,h);
  for(let i=0;i<700;i++){ const x=R()*w,y=R()*h,r=20+R()*90, d=(R()-.5)*16; const a=0.03+R()*0.04;
    for(const ox of [-w,0,w]) for(const oy of [-h,0,h]){ const gr=g.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r); const c=d>0?'255,245,225':'120,100,75'; gr.addColorStop(0,`rgba(${c},${a})`); gr.addColorStop(1,`rgba(${c},0)`); g.fillStyle=gr; g.fillRect(x+ox-r,y+oy-r,2*r,2*r);} }
  const id=g.getImageData(0,0,w,h); const d=id.data; for(let i=0;i<d.length;i+=4){ const n=(R()-.5)*30; d[i]+=n; d[i+1]+=n; d[i+2]+=n*0.9; } g.putImageData(id,0,0);
},{repeat:true});
plasterTex.repeat.set(1/4,1/4);

const tileTex = canvasTex(1024,1024,(g,w,h)=>{
  const n=2, s=w/n; for(let i=0;i<n;i++)for(let j=0;j<n;j++){ const v=46+R()*9; g.fillStyle=`rgb(${v+4},${v+2},${v-2})`; g.fillRect(i*s,j*s,s,s);
    for(let k=0;k<1400;k++){ const a=R()*0.08; g.fillStyle=`rgba(${R()>.5?255:0},${R()>.5?255:0},${R()>.5?255:0},${a})`; g.fillRect(i*s+R()*s,j*s+R()*s,2+R()*6,2+R()*6);} }
  g.fillStyle='rgba(8,8,8,0.9)'; g.fillRect(0,0,w,5); g.fillRect(0,0,5,h); g.fillRect(s-2,0,5,h); g.fillRect(0,s-2,w,5);
},{repeat:true});

const jaliAlpha = canvasTex(1024,1024,(g,w,h)=>{
  g.fillStyle='#fff'; g.fillRect(0,0,w,h); g.fillStyle='#000';
  const n=3, c=w/n;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){ const cx=(i+.5)*c, cy=(j+.5)*c, a=c*0.40;
    const sq=(ang,r)=>{ g.save(); g.translate(cx,cy); g.rotate(ang); g.fillRect(-r,-r,2*r,2*r); g.restore(); };
    sq(0,a*0.72); sq(Math.PI/4,a*0.72);
    // small diamonds at cell corners
    for(const [ox,oy] of [[0,0],[c,0],[0,c],[c,c]]){ g.save(); g.translate(i*c+ox,j*c+oy); g.rotate(Math.PI/4); g.fillRect(-c*0.085,-c*0.085,c*0.17,c*0.17); g.restore(); } }
  // re-fill centres lightly to leave a bronze rosette
  g.fillStyle='#fff'; for(let i=0;i<n;i++)for(let j=0;j<n;j++){ g.beginPath(); g.arc((i+.5)*c,(j+.5)*c,c*0.045,0,7); g.fill(); }
},{srgb:false,repeat:true});

const interiorTex = canvasTex(256,256,(g,w,h)=>{
  const gr=g.createLinearGradient(0,0,0,h); gr.addColorStop(0,'#fff1d0'); gr.addColorStop(0.18,'#e8a65e'); gr.addColorStop(1,'#6e3a1c'); g.fillStyle=gr; g.fillRect(0,0,w,h);
  g.fillStyle='rgba(30,12,4,0.55)'; g.fillRect(w*0.1,h*0.64,w*0.42,h*0.2); g.fillRect(w*0.62,h*0.5,w*0.2,h*0.34); g.fillRect(0,h*0.88,w,h*0.12);
  g.fillStyle='rgba(255,230,170,0.9)'; for(const x of [0.25,0.7]){ g.beginPath(); g.arc(w*x,h*0.07,9,0,7); g.fill(); }
});

function glowTex(kind){
  const w=128,h=kind==='wash'||kind==='beam'?256:128;
  return canvasTex(w,h,(g,W,H)=>{ const id=g.createImageData(W,H); for(let y=0;y<H;y++)for(let x=0;x<W;x++){ const u=(x/(W-1))*2-1; const v=1-(y/(H-1)); let I=0;
      if(kind==='wash'){ const wd=0.22+0.62*v; I=Math.exp(-(u*u)/(wd*wd))*Math.pow(1-v,1.7)*(0.35+0.65*Math.exp(-v*5)); I+=0.6*Math.exp(-(u*u)/0.02-(v*v)/0.012); }
      else if(kind==='beam'){ I=Math.exp(-u*u/0.12)*Math.pow(1-v,1.2)*Math.pow(Math.min(1,v*8),1); }
      else if(kind==='pool'){ const r2=u*u+((v*2-1)**2); I=Math.exp(-r2*4.0); }
      else { const r2=u*u+((v*2-1)**2); I=Math.exp(-r2*9)+0.25*Math.exp(-r2*2.5); }
      const k=(y*W+x)*4; id.data[k]=id.data[k+1]=id.data[k+2]=255; id.data[k+3]=clamp(I)*255; } g.putImageData(id,0,0); },{srgb:false});
}
const T_WASH=glowTex('wash'), T_POOL=glowTex('pool'), T_SPR=glowTex('sprite'), T_BEAM=glowTex('beam');

/* ------------------------------------------------------------ cue system */
const updaters=[];
const cue=(start,dur)=>T=>smooth((T-start)/dur);
function onCue(start,dur,fn){ const f=cue(start,dur); updaters.push(T=>fn(f(T),T)); }

function addMat(color,gain=1,opts={}){ return new THREE.MeshBasicMaterial({color:color.clone().multiplyScalar(gain),toneMapped:true,...opts}); }
function glowMat(map,color,opacity){ return new THREE.MeshBasicMaterial({map,color:color.clone(),transparent:true,opacity,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}); }

/* ------------------------------------------------------------- renderer */
export async function init(W,H){
  const renderer=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(1); renderer.setSize(W,H);
  renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.0;
  document.body.appendChild(renderer.domElement);
  const scene=new THREE.Scene();
  scene.fog=new THREE.FogExp2(0x0a1226,0.0016);
  const camera=new THREE.PerspectiveCamera(45.8,W/H,0.3,4000); // 24mm on full-frame sensor, 16:9 crop

  /* sky */
  const skyU={uNight:{value:0.1},uMoon:{value:new THREE.Vector3(-0.45,0.62,0.64).normalize()}};
  const sky=new THREE.Mesh(new THREE.SphereGeometry(1800,48,24),new THREE.ShaderMaterial({uniforms:skyU,side:THREE.BackSide,depthWrite:false,fog:false,
    vertexShader:`varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader:`varying vec3 vD; uniform float uNight; uniform vec3 uMoon;
      float h31(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      void main(){ vec3 d=normalize(vD); float h=max(d.y,0.);
        vec3 zD=vec3(.006,.018,.07), hD=vec3(.085,.12,.27), zN=vec3(.0012,.0035,.020), hN=vec3(.012,.026,.085);
        vec3 z=mix(zD,zN,uNight), hz=mix(hD,hN,uNight);
        vec3 c=mix(hz,z,pow(h,.5));
        vec3 sunDir=normalize(vec3(.55,-.12,-.83)); float s=max(dot(d,sunDir),0.);
        c+=vec3(.55,.20,.08)*pow(s,6.)*exp(-h*9.)*(1.-uNight)*.9 + vec3(.20,.08,.10)*pow(s,2.)*exp(-h*4.)*(1.-uNight)*.5;
        vec3 sp=d*220.; vec3 id=floor(sp); float r=h31(id); vec3 f=fract(sp)-.5; float st=step(.9965,r)*smoothstep(.22,.0,length(f))*smoothstep(.04,.3,h);
        c+=vec3(.85,.9,1.)*st*(0.2+0.8*uNight)*1.5*(0.5+h31(id+7.));
        float m=dot(d,normalize(uMoon)); c+=vec3(1.,.95,.85)*smoothstep(.99965,.9999,m)*8.; c+=vec3(.25,.3,.5)*pow(max(m,0.),180.)*.8+vec3(.08,.1,.18)*pow(max(m,0.),12.)*.6;
        if(d.y<0.) c=hz*.8; gl_FragColor=vec4(c,1.); }`}));
  sky.renderOrder=-10; scene.add(sky);

  /* lights */
  const hemi=new THREE.HemisphereLight(0x5a78c0,0x1a1a22,0.55); scene.add(hemi);
  const moon=new THREE.DirectionalLight(0x8fa6e0,1.1); moon.position.set(-45,62,64); scene.add(moon);
  const warmFill=new THREE.AmbientLight(0xffb070,0.0); scene.add(warmFill);
  const fill=new THREE.DirectionalLight(0x6f86c0,0.55); fill.position.set(70,30,-10); scene.add(fill);
  const fill2=new THREE.DirectionalLight(0x7088c0,0.35); fill2.position.set(10,25,90); scene.add(fill2);

  /* env map from dusk sky */
  const pm=new THREE.PMREMGenerator(renderer); const envScene=new THREE.Scene(); envScene.add(sky.clone()); scene.environment=pm.fromScene(envScene,0.02).texture; scene.environmentIntensity=0.5;

  /* --------------------------------------------------------- materials */
  const plaster=new THREE.MeshStandardMaterial({map:plasterTex,bumpMap:plasterTex,bumpScale:1.1,roughness:0.93,metalness:0,color:0xffffff});
  const plasterSide=new THREE.MeshStandardMaterial({map:plasterTex,color:0xb8a88c,roughness:0.95});
  const roofMat=new THREE.MeshStandardMaterial({color:0x6d675f,roughness:0.95});
  const bronze=new THREE.MeshStandardMaterial({color:0x5a3c24,metalness:0.85,roughness:0.38});
  const blackMetal=new THREE.MeshStandardMaterial({color:0x07080a,metalness:0.8,roughness:0.35});
  const stone=new THREE.MeshStandardMaterial({color:0xcbbb9c,roughness:0.85,map:plasterTex});
  const glassMat=new THREE.MeshStandardMaterial({color:0x0b1520,metalness:0.95,roughness:0.06,transparent:true,opacity:0.32,envMapIntensity:1.6});
  const woodMat=new THREE.MeshStandardMaterial({color:0x3b2416,roughness:0.55,metalness:0.1});
  const jaliMat=new THREE.MeshStandardMaterial({color:0x6b4a2c,alphaMap:jaliAlpha,alphaTest:0.5,metalness:0.7,roughness:0.42,side:THREE.DoubleSide});
  const jaliBackDark=new THREE.Color(0.01,0.012,0.02);

  const building=new THREE.Group(); scene.add(building);
  const S=0.0455, X=px=>(px-500)*S, Y=py=>(277-py)*S;
  const fr=(a,b,t,bt)=>({x0:X(a),x1:X(b),y1:Y(t),y0:Y(bt)});
  const fa=(a,b,apex,bt)=>({arch:true,x0:X(a),x1:X(b),yTop:Y(apex),y0:Y(bt)});

  function mkShape(pts){ const s=new THREE.Shape(); pts.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1])); return s; }
  function holePath(h){ const p=new THREE.Path(); if(h.arch){ const r=(h.x1-h.x0)/2, ys=h.yTop-r; p.moveTo(h.x0,h.y0); p.lineTo(h.x1,h.y0); p.lineTo(h.x1,ys); p.absarc((h.x0+h.x1)/2,ys,r,0,Math.PI,false); p.lineTo(h.x0,h.y0);} else { p.moveTo(h.x0,h.y0); p.lineTo(h.x1,h.y0); p.lineTo(h.x1,h.y1); p.lineTo(h.x0,h.y1); p.lineTo(h.x0,h.y0);} return p; }
  function layer(parent,pts,holes,zFront,depth){ const s=mkShape(pts); holes.forEach(h=>s.holes.push(holePath(h))); const g=new THREE.ExtrudeGeometry(s,{depth,bevelEnabled:false,curveSegments:28}); const m=new THREE.Mesh(g,[plaster,plasterSide]); m.position.z=zFront-depth; parent.add(m); return m; }
  function box(parent,w,h,d,x,y,z,mat){ const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat); m.position.set(x,y,z); parent.add(m); return m; }

  /* emissive primitives (cue-controlled) */
  function ledBar(parent,w,h,d,x,y,z,start,dur,gain=3.2,col=WARM_SOFT){ const mat=addMat(col,0); const m=box(parent,w,h,d,x,y,z,mat); onCue(start,dur,v=>{ mat.color.copy(col).multiplyScalar(v*gain); m.visible=v>0.002; }); return m; }
  function wash(parent,tex,w,h,x,y,z,start,dur,op=0.7,col=WARM,{flip=false,climb=true}={}){ const mat=glowMat(tex,col,0); const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),mat); parent.add(m);
    onCue(start,dur,v=>{ mat.opacity=op*v; m.visible=v>0.002; const k=climb?0.18+0.82*smooth(v*1.1):1; m.scale.set(w,h*k,1); m.position.set(x,flip?y-h*k/2+h/2*0:y+h*k/2,z); if(flip){ m.rotation.z=Math.PI; m.position.y=y-h*k/2; } }); return m; }
  function pool(parent,w,d,x,z,start,dur,op=0.7,col=WARM,y=0.015){ const mat=glowMat(T_POOL,col,0); const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),mat); m.rotation.x=-Math.PI/2; m.position.set(x,y,z); parent.add(m); onCue(start,dur,v=>{mat.opacity=op*v; m.visible=v>0.002;}); return m; }
  function spriteGlow(parent,tex,s,x,y,z,start,dur,op=0.6,col=WARM,sy=null){ const mat=new THREE.SpriteMaterial({map:tex,color:col,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false}); const sp=new THREE.Sprite(mat); sp.scale.set(s,sy||s,1); sp.position.set(x,y,z); parent.add(sp); onCue(start,dur,v=>{mat.opacity=op*v; sp.visible=v>0.002;}); return sp; }

  function archLine(parent,cx,ys,r,z,start,dur,gain=3.4){ const pts=[]; for(let i=0;i<=24;i++){ const a=Math.PI*i/24; pts.push(new THREE.Vector3(cx+Math.cos(a)*r,ys+Math.sin(a)*r,z)); }
    const g=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),48,0.028,6); const mat=addMat(WARM_SOFT,0); const m=new THREE.Mesh(g,mat); parent.add(m); onCue(start,dur,v=>{mat.color.copy(WARM_SOFT).multiplyScalar(v*gain); m.visible=v>0.002;}); }

  /* ------------------------------------------------------ opening kinds */
  const ZG=-0.5, ZB=-1.26; // glass depth, interior back plane depth (base layer front is z=0)
  function interior(parent,h,start,dur,zb=ZB){ const w=h.x1-h.x0, ht=(h.arch?h.yTop:h.y1)-h.y0; const mat=new THREE.MeshBasicMaterial({map:interiorTex,color:new THREE.Color(0,0,0)}); const m=new THREE.Mesh(new THREE.PlaneGeometry(w+0.1,ht+0.1),mat); m.position.set((h.x0+h.x1)/2,h.y0+ht/2,zb); parent.add(m);
    const dark=new THREE.Color(0.012,0.014,0.02); onCue(start,dur,v=>{ mat.color.copy(dark).lerp(WARM_SOFT,v).multiplyScalar(lerp(1,1.25,v)); }); return m; }
  function glazed(parent,h,start,dur,{doors=false}={}){ const w=h.x1-h.x0, top=h.arch?h.yTop:h.y1, ht=top-h.y0, cx=(h.x0+h.x1)/2;
    interior(parent,h,start,dur);
    // glass
    if(h.arch){ const r=w/2, ys=h.yTop-r; const s=new THREE.Shape(); s.moveTo(h.x0,h.y0); s.lineTo(h.x1,h.y0); s.lineTo(h.x1,ys); s.absarc(cx,ys,r,0,Math.PI,false); const gm=new THREE.Mesh(new THREE.ShapeGeometry(s,24),glassMat); gm.position.z=ZG; parent.add(gm); }
    else { const gm=new THREE.Mesh(new THREE.PlaneGeometry(w,ht),glassMat); gm.position.set(cx,h.y0+ht/2,ZG); parent.add(gm); }
    // frame + mullions
    const ft=0.07, fd=0.1; const fz=ZG+0.02;
    if(!h.arch){ box(parent,w,ft,fd,cx,h.y0+ft/2,fz,blackMetal); box(parent,w,ft,fd,cx,top-ft/2,fz,blackMetal); box(parent,ft,ht,fd,h.x0+ft/2,h.y0+ht/2,fz,blackMetal); box(parent,ft,ht,fd,h.x1-ft/2,h.y0+ht/2,fz,blackMetal);
      const nv=Math.max(1,Math.round(w/0.95)); for(let i=1;i<nv;i++) box(parent,0.05,ht,fd,h.x0+w*i/nv,h.y0+ht/2,fz,blackMetal);
      box(parent,w,0.05,fd,cx,h.y0+ht*0.8,fz,blackMetal); if(!doors) box(parent,w,0.04,fd,cx,h.y0+ht*0.4,fz,blackMetal); }
    // sill
    box(parent,w+0.14,0.07,0.34,cx,h.y0-0.02,ZG+0.1,stone);
  }
  function jali(parent,h,start,dur,{lowerOnly=false}={}){ const w=h.x1-h.x0, ht=h.y1-h.y0; const jy0=h.y0, jh=lowerOnly?ht*0.5:ht; const cx=(h.x0+h.x1)/2;
    const back=new THREE.Mesh(new THREE.PlaneGeometry(w,jh),new THREE.MeshBasicMaterial({color:jaliBackDark.clone()})); back.position.set(cx,jy0+jh/2,ZG-0.2); parent.add(back);
    onCue(start,dur,v=>{ back.material.color.copy(jaliBackDark).lerp(WARM,v).multiplyScalar(lerp(1,1.6,v)); });
    const tex=jaliAlpha.clone(); tex.needsUpdate=true; tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(w/0.9,jh/0.9);
    const jm=jaliMat.clone(); jm.alphaMap=tex; const jp=new THREE.Mesh(new THREE.PlaneGeometry(w,jh),jm); jp.position.set(cx,jy0+jh/2,ZG-0.12); parent.add(jp);
    const ft=0.06; box(parent,w,ft,0.12,cx,jy0+jh-ft/2,ZG-0.1,bronze); box(parent,w,ft,0.12,cx,jy0+ft/2,ZG-0.1,bronze); box(parent,ft,jh,0.12,h.x0+ft/2,jy0+jh/2,ZG-0.1,bronze); box(parent,ft,jh,0.12,h.x1-ft/2,jy0+jh/2,ZG-0.1,bronze);
    // light falling across the screen from the hood
    wash(parent,T_WASH,w*0.95,jh*1.05,cx,jy0+jh,ZG-0.05,start,dur,0.5,WARM,{flip:true,climb:false}); }
  function hood(parent,h,z,start,dur){ const w=h.x1-h.x0, cx=(h.x0+h.x1)/2; box(parent,w+0.5,0.12,0.62,cx,h.y1+0.07,z+0.3,stone); ledBar(parent,w+0.3,0.03,0.03,cx,h.y1-0.0,z+0.58,start,dur,3.4); }
  function door(parent,h,start,dur){ const w=h.x1-h.x0, cx=(h.x0+h.x1)/2, r=w/2, ys=h.yTop-r; interior(parent,h,start+1.0,dur,-1.2);
    const s=new THREE.Shape(); s.moveTo(h.x0,h.y0); s.lineTo(h.x1,h.y0); s.lineTo(h.x1,ys); s.absarc(cx,ys,r,0,Math.PI,false); const dm=new THREE.Mesh(new THREE.ShapeGeometry(s,24),woodMat); dm.position.z=-0.7; parent.add(dm);
    box(parent,0.03,ys-h.y0,0.06,cx,(ys+h.y0)/2,-0.66,blackMetal); for(const sx of [-1,1]) for(const sy of [0.25,0.7]) box(parent,w*0.34,(ys-h.y0)*0.28,0.03,cx+sx*w*0.25,h.y0+(ys-h.y0)*sy,-0.67,new THREE.MeshStandardMaterial({color:0x2a170d,roughness:0.6}));
    box(parent,0.04,0.28,0.05,cx-0.12,h.y0+1.1,-0.62,bronze); box(parent,0.04,0.28,0.05,cx+0.12,h.y0+1.1,-0.62,bronze); }

  /* ----------------------------------------------------- MAIN (FRONT) ELEVATION */
  const front=new THREE.Group(); building.add(front);
  const zBase=0;
  // openings (px from the front elevation)
  const HO={
    archL:[fa(66,82,65,90),fa(108,124,65,90)], archR:[fa(849,865,65,90),fa(889,905,65,90),fa(930,946,65,90)],
    jaliL:fr(70,120,130,188), doorL:fr(62,135,205,270), narrowL:fr(192,210,128,190), winL:fr(182,230,205,270),
    bayU:[fr(297,350,130,190),fr(372,425,130,190),fr(447,500,130,190),fr(522,575,130,190)],
    bayL:[fr(297,345,205,270),fa(380,428,195,268),fr(447,497,205,270),fr(522,572,205,270)],
    lowV:fa(600,632,207,268), jaliR:fr(650,695,130,190), winR:fr(650,697,205,270),
    narrowR:fr(778,800,130,190), winR2:fr(765,810,205,270), winR3:fr(875,940,205,270),
  };
  const baseHoles=[...HO.archL,...HO.archR,HO.jaliL,HO.doorL,HO.narrowL,HO.winL,...HO.bayU,...HO.bayL,HO.lowV,HO.jaliR,HO.winR,HO.narrowR,HO.winR2,HO.winR3];
  const P=(a,b)=>[X(a),Y(b)];
  layer(front,[P(22,277),P(22,57),P(178,57),P(178,77),P(735,77),P(735,55),P(975,55),P(975,277)],baseHoles,0,1.3);
  // left tower: recessed panel (hole) – front shell
  const towerLHoles=[HO.archL[0],HO.archL[1],fr(45,150,97,277)];
  layer(front,[P(22,277),P(22,57),P(178,57),P(178,277)],towerLHoles,0.6,1.9).position.z+=0;
  // right tower shell: arched recess, three arch windows, large blank recessed panel
  layer(front,[P(735,277),P(735,55),P(975,55),P(975,277)],[...HO.archR,fa(760,822,88,277),fr(858,960,97,260)],0.6,1.9);
  // central bay frame
  layer(front,[P(287,277),P(287,120),P(585,120),P(585,277)],[...HO.bayU,...HO.bayL],0.4,1.7);
  // small lower volume with arched door
  layer(front,[P(588,277),P(588,190),P(640,190),P(640,277)],[HO.lowV],0.5,1.8);
  // plinth
  box(front,X(975)-X(22)+0.4,0.18,0.5,(X(22)+X(975))/2,0.09,0.25,new THREE.MeshStandardMaterial({color:0x5b554d,roughness:0.9}));
  // body masses behind
  const bodyMat=[plaster];
  box(building,X(178)-X(22),Y(57),10.6,(X(22)+X(178))/2,Y(57)/2,-6.6,plaster); box(building,X(735)-X(178),Y(77),10.6,(X(178)+X(735))/2,Y(77)/2,-6.6,plaster); box(building,20.3-X(735),Y(55),10.6,(X(735)+20.3)/2,Y(55)/2,-6.6,plaster);
  box(building,X(735)-X(178),Y(77)-Y(57)+0.02,10.6,(X(178)+X(735))/2,Y(57)+0.0,-6.6,roofMat).visible=false;
  // roof slab + parapet detail on lower roof
  const roof1=box(building,X(735)-X(178),0.12,12.6,(X(178)+X(735))/2,Y(77)+0.06,-6.0,roofMat);
  const roofT1=box(building,X(178)-X(22)+0.4,0.18,12.6,(X(22)+X(178))/2,Y(57)+0.09,-6.0,roofMat);
  const roofT2=box(building,X(975)-X(735)+0.4,0.18,12.6,(X(735)+X(975))/2,Y(55)+0.09,-6.0,roofMat);
  // rooftop clutter
  const rc=new THREE.MeshStandardMaterial({color:0x8a857c,roughness:0.8});
  for(let i=0;i<7;i++) box(building,1.6+R(),0.9,1.2,X(220+i*70),Y(77)+0.6,-5-R()*3,rc);
  for(let i=0;i<2;i++){ const t=new THREE.Mesh(new THREE.CylinderGeometry(0.9,0.9,1.5,16),new THREE.MeshStandardMaterial({color:0xe6dfd0,roughness:0.6,metalness:0.1})); t.position.set(X(300+i*180),Y(77)+0.9,-7.5); building.add(t); }

  // fill openings
  const t0=(px)=>clamp((px-22)/(975-22));      // 0..1 along facade
  const ST={ win:15.2, arch:17.0, jali:24.6, ent:27.6 };
  const allGlaze=[HO.doorL,HO.winL,...HO.bayL.filter(h=>!h.arch),HO.winR,HO.winR2,HO.winR3];
  const px=h=>(h.x0+h.x1)/2/S+500;
  for(const h of allGlaze){ glazed(front,h,ST.win+t0(px(h))*3.6,3.0,{doors:true}); }
  glazed(front,HO.narrowL,ST.win+0.5,3); glazed(front,HO.narrowR,ST.win+3.0,3);
  // jali windows
  const jStart=h=>ST.jali+t0(px(h))*5.8;
  jali(front,HO.jaliL,jStart(HO.jaliL),3.4); jali(front,HO.jaliR,jStart(HO.jaliR),3.4);
  // narrow windows are glazing with jali balustrade screen
  jali(front,{...HO.narrowL,y1:HO.narrowL.y0+ (HO.narrowL.y1-HO.narrowL.y0)*0.5},jStart(HO.narrowL),3.4);
  jali(front,{...HO.narrowR,y1:HO.narrowR.y0+ (HO.narrowR.y1-HO.narrowR.y0)*0.5},jStart(HO.narrowR),3.4);
  HO.bayU.forEach((h,i)=>{ const st=jStart(h); if(i%2===0){ jali(front,h,st,3.4); } else { glazed(front,{...h,y0:h.y0+(h.y1-h.y0)*0.45},st-1,3.0,{doors:true}); jali(front,{...h,y1:h.y1},st,3.4,{lowerOnly:true}); }
    hood(front,h,-0.1,ST.win+t0(px(h))*3.6+0.6,3.0); });
  hood(front,HO.jaliL,-0.1,ST.win+0.8,3); hood(front,HO.jaliR,-0.1,ST.win+2.5,3);
  [HO.narrowL,HO.narrowR].forEach(h=>hood(front,h,-0.1,ST.win+1.0,3));
  // doors
  door(front,HO.bayL[1],ST.ent,3.2); door(front,HO.lowV,ST.ent+1.3,3.2);
  for(const h of [HO.bayL[1],HO.lowV]){ const cx=(h.x0+h.x1)/2, r=(h.x1-h.x0)/2; archLine(front,cx,h.yTop-r,r,-0.02,ST.ent-0.4,3.2); }
  // arched upper windows (tiny jali arch lights)
  for(const h of [...HO.archL,...HO.archR]){ const cx=(h.x0+h.x1)/2, r=(h.x1-h.x0)/2, ys=h.yTop-r;
    const w=h.x1-h.x0; const s=new THREE.Shape(); s.moveTo(h.x0,h.y0); s.lineTo(h.x1,h.y0); s.lineTo(h.x1,ys); s.absarc(cx,ys,r,0,Math.PI,false);
    const back=new THREE.MeshBasicMaterial({color:jaliBackDark.clone()}); const bm=new THREE.Mesh(new THREE.ShapeGeometry(s,16),back); bm.position.z=-0.75; front.add(bm);
    const tex=jaliAlpha.clone(); tex.needsUpdate=true; tex.wrapS=tex.wrapT=THREE.RepeatWrapping; tex.repeat.set(w/0.7,(h.yTop-h.y0)/0.7); const jm=jaliMat.clone(); jm.alphaMap=tex; const jmesh=new THREE.Mesh(new THREE.ShapeGeometry(s,16),jm); jmesh.position.z=-0.55; // shape uv in meters
    jmesh.geometry.attributes.uv.array.forEach((v,i,a)=>{}); front.add(jmesh);
    const st=ST.arch+(px(h)>500?1.6:0)+R()*0.6; onCue(st,3.2,v=>{ back.color.copy(jaliBackDark).lerp(WARM,v).multiplyScalar(lerp(1,1.7,v)); });
    archLine(front,cx,ys,r,-0.01,st,3.2,2.8); }
  // tower: large arched recess (right) – rim + light
  { const h=fa(760,822,88,277); const cx=(X(760)+X(822))/2, r=(X(822)-X(760))/2, ys=Y(88)-r; archLine(front,cx,ys,r,0.58,ST.arch+0.5,3.4,3.2);
    wash(front,T_WASH,r*2.2,Y(88)+0.6,cx,0,0.03,ST.arch+0.8,3.6,0.65,WARM_SOFT); }
  // top linear light on right tower panel, and left tower hood
  ledBar(front,X(960)-X(858),0.05,0.06,(X(858)+X(960))/2,Y(97),0.62-0.0,ST.arch+2.8,3.0,3.6);
  wash(front,T_WASH,X(960)-X(858),Y(97)-0.8,(X(858)+X(960))/2,Y(97)+0.0,0.64,ST.arch+3.0,3.4,0.55,WARM_SOFT,{flip:true,climb:false});
  ledBar(front,X(150)-X(45),0.05,0.06,(X(45)+X(150))/2,Y(97),0.62,ST.arch-0.5,3.0,3.6);
  wash(front,T_WASH,X(150)-X(45),Y(97)-3.0,(X(45)+X(150))/2,Y(97),0.64,ST.arch-0.4,3.4,0.5,WARM_SOFT,{flip:true,climb:false});

  // steps
  function steps(x0,x1,z0,n=3){ const m=[]; for(let i=0;i<n;i++){ const b=box(front,x1-x0+i*0.5,0.16,0.42*(n-i)+ -0.0,(x0+x1)/2,0.08+i*0.16,z0+0.21*(n-i)-0.1+0.2,stone); b.position.y=0.08+ (n-1-i)*0.16; b.scale.set(1,1,1); }
    for(let i=0;i<n;i++){ const y=0.16*(n-i); }
  }
  function stepSet(x0,x1,start){ const n=3, rise=0.17, run=0.42; for(let i=0;i<n;i++){ const w=x1-x0+ (n-1-i)*0.0+ i*0.0; const b=box(front,(x1-x0)+0.9*(i/(n-1)),rise,run*(i+1)+0.2,(x0+x1)/2,rise*(n-1-i)+rise/2,0.0+ (run*(i+1)+0.2)/2 +(0.3) ,stone); b.position.y=rise*(n-1-i)+rise/2;
      ledBar(front,(x1-x0)+0.9*(i/(n-1)),0.025,0.03,(x0+x1)/2,rise*(n-1-i)+0.02,0.3+run*(i+1)+0.2+0.01,start+i*0.4,2.8,3.0); } }
  // simplified, correct steps: three treads descending outward
  for(const [a,b,st] of [[335,440,ST.ent],[530,635,ST.ent+1.2],[66,134,ST.win+0.5]]){
    const x0=X(a),x1=X(b); for(let i=0;i<3;i++){ const rise=0.17, run=0.4; const depth=0.55+run*(3-i); const bx=box(front,(x1-x0)+i*0.0+ (2-i)*0.5,rise*(3-i),depth,(x0+x1)/2,rise*(3-i)/2,depth/2-0.15,stone); bx.position.z=depth/2-0.15+0.0; }
    for(let i=0;i<3;i++){ const run=0.4; const dz=0.55+run*(3-i)-0.15; ledBar(front,(x1-x0)+(2-i)*0.5,0.025,0.03,(x0+x1)/2,0.17*(3-i)-0.015,dz+0.012,st+i*0.35,2.8,3.0); } }

  // piers uplights (ground fixtures + climbing wash + beams)
  const wallZ=p=> (p<178||p>735)?0.62 : (p>=287&&p<=585)?0.42 : (p>=588&&p<=640)?0.52 : 0.02;
  const wallH=p=> (p<178)?Y(57):(p>735)?Y(55):(p>=287&&p<=585)?Y(120):(p>=588&&p<=640)?Y(190):Y(77);
  const ups=[38,170,200,291,357,433,438,512,583,614,647,700,752,830,845,968];
  ups.forEach((p,i)=>{ const x=X(p), z=wallZ(p), h=wallH(p); const st=8.2+t0(p)*4.2;
    ledBar(front,0.5,0.05,0.14,x,0.04,z+0.28,st,2.0,6.0);
    wash(front,T_WASH,3.4,Math.min(h*0.98,10),x,0.0,z+0.02,st+0.6,4.0,0.62,WARM);
    pool(front,3.4,2.4,x,z+0.9,st,2.6,0.55);
    if(i%2===0) spriteGlow(front,T_BEAM,1.6,x,3.0,z+0.4,st+1.5,4,0.16,WARM_SOFT,6.0);
  });
  // glazed ground floor spill (pools below big windows)
  for(const h of allGlaze){ pool(front,(h.x1-h.x0)*1.2,2.0,(h.x0+h.x1)/2,1.6,ST.win+t0(px(h))*3.6+0.5,3.6,0.22,WARM_SOFT); }
  // planters in front of the elevation
  const grassGeo=new THREE.ConeGeometry(0.02,0.55,3,1,true); grassGeo.translate(0,0.275,0);
  const planters=[]; // {x,z,w,d,start,x0..}
  function planter(parent,x,z,w,d,start,hgt=0.55,y=0){ const b=box(parent,w,hgt,d,x,y+hgt/2,z,stone); ledBar(parent,w-0.05,0.025,0.03,x,y+0.05,z+d/2+0.012,start,3.0,3.0); ledBar(parent,w-0.05,0.025,0.03,x,y+0.05,z-d/2-0.012,start,3.0,3.0); planters.push({x:x,y:y+hgt,z,w,d,parent,start}); b.castShadow=false; }
  planter(front,X(280),3.0,X(305)-X(255)+0.5,1.3,ST.win+4,0.55);
  planter(front,X(710),3.0,X(735)-X(685)+0.5,1.3,ST.win+7,0.55);
  planter(front,X(225)-0.3,2.0,2.6,1.1,ST.win+3,0.5); planter(front,X(660),2.0,2.6,1.1,ST.win+6,0.5);

  /* ------------------------------------------- EAST (SIDE) ELEVATION / WING */
  const S2=0.0378, X2=px=>(px-40)*S2, Y2=py=>(388-py)*S2;
  const east=new THREE.Group(); east.position.set(X(975),0,0); east.rotation.y=Math.PI/2; building.add(east);
  const f2r=(a,b,t,bt)=>({x0:X2(a),x1:X2(b),y1:Y2(t),y0:Y2(bt)});
  const balc=[225,388,545,672,823].map((a,i)=>f2r(a,a+(i<3?60:54),232,292));
  const gw=[[163,200],[294,334],[396,442],[549,600],[673,687],[709,721],[820,832],[855,868]].map(([a,b])=>f2r(a,b,316,354));
  const P2=(a,b)=>[X2(a),Y2(b)];
  const eastHoles=[...balc,...gw];
  layer(east,[P2(40,388),P2(40,185),P2(70,185),P2(70,180),P2(140,180),P2(140,165),P2(640,165),P2(640,172),P2(940,172),P2(940,388)],eastHoles,0,1.3);
  // setback masses at the front end (px 40-140)
  box(east,X2(70)-X2(40)+0.2,Y2(185),0.6,(X2(40)+X2(70))/2,Y2(185)/2,0.3,plaster);
  box(east,X2(140)-X2(70),Y2(180),0.35,(X2(70)+X2(140))/2,Y2(180)/2,0.17,plaster);
  // body
  box(building,10,Y2(165),34.2,15.3,Y2(165)/2,-17.2,plaster);
  box(east,0.1,0.1,0.1,0,0,0,plaster).visible=false;
  const roofW=box(building,11.2,0.14,34.6,15.7,Y2(165)+0.07,-17.2,roofMat);
  box(building,X(975)-X(22)+0.0,0.0,0.0,0,0,0,plaster).visible=false;
  // rear block continuation (main block behind-courtyard side walls)
  box(building,X(975)-X(22)-10.4,Y(77),0.0,0,0,0,plaster).visible=false;
  const ES={win:17.6,jali:32.4,pl:33.0};
  const el=(px)=>clamp((px-40)/900);
  balc.forEach((h,i)=>{ const st=ES.jali+el(i*160+225)*5.2; jali(east,h,st,3.2,{lowerOnly:true}); glazed(east,{...h,y0:h.y0+(h.y1-h.y0)*0.5},st-1.0,3.0,{doors:true}); hood(east,h,-0.1,st-0.6,3); box(east,(h.x1-h.x0)+0.4,0.08,0.5,(h.x0+h.x1)/2,h.y0-0.02,0.0,stone); });
  gw.forEach((h,i)=>glazed(east,h,ES.win+el((h.x0)/S2+40)*4.2,3.0,{doors:true}));
  // wash lights east
  [50,104,148,300,370,452,540,635,740,818,895,938].forEach((p,i)=>{ const x=X2(p), st=ES.win+el(p)*4.2+1.0; ledBar(east,0.45,0.05,0.12,x,0.04,0.55,st,2,6.0); wash(east,T_WASH,3.0,Y2(172)*0.95,x,0,0.03,st+0.6,4.0,0.78,WARM); pool(east,3,2.2,x,0.9,st,2.6,0.5); });
  // east planters
  [[137,290],[338,390],[446,548],[725,815],[893,945]].forEach(([a,b],i)=>{ planter(east,(X2(a)+X2(b))/2,0.95,X2(b)-X2(a),1.0,ES.pl+el((a+b)/2)*4,0.55); });

  /* ------------------------------------------------- other walls (plain) */
  // left (west) end, rear walls: windows + simple wash lights
  const west=new THREE.Group(); west.position.set(X(22),0,0); west.rotation.y=-Math.PI/2; building.add(west);
  { const hh=[fa(0,0,0,0)]; }
  const plainWin=(parent,x0,x1,y0,y1,start)=>{ const h={x0,x1,y0,y1}; glazed(parent,h,start,3,{doors:true}); };
  // west wall (local x runs towards the viewer's right when looking at it from outside = world -z -> +z flipped)
  for(let i=0;i<3;i++){ plainWin(west,-11+i*3.2,-9.4+i*3.2,1.0,3.4,ST.win+1+i); plainWin(west,-11+i*3.2,-9.4+i*3.2,5.4,7.8,ST.win+2+i); }
  for(let i=0;i<2;i++){ const x=-8+i*8; ledBar(west,0.5,0.05,0.14,x,0.04,0.3,ST.win+2,2,6); wash(west,T_WASH,3.4,8.5,x,0,0.02,ST.win+2.6,4,0.7,WARM); }
  // rear wall of main block + inner face of wing (courtyard)
  const rear=new THREE.Group(); rear.position.set(0,0,-11.9); rear.rotation.y=Math.PI; building.add(rear);
  for(let i=0;i<8;i++){ const x=-17+i*4.2; plainWin(rear,x,x+1.5,1.0,3.3,22+i*0.5); plainWin(rear,x,x+1.5,5.2,7.6,23+i*0.5); }
  for(let i=0;i<5;i++){ const x=-17+i*8; ledBar(rear,0.5,0.05,0.14,x,0.04,0.4,41+i*0.5,2,6); wash(rear,T_WASH,3.4,8.5,x,0,0.02,41.4+i*0.5,4,0.7,WARM); }
  // parapet cap lines at top of long wing roof (soft line)
  ledBar(east,X2(940)-X2(140),0.04,0.05,(X2(140)+X2(940))/2,Y2(168)+0.02,0.06,ES.win+6,3,2.2);

  /* --------------------------------------------------------- GROUND / SITE */
  const site=new THREE.Group(); scene.add(site);
  // terrain
  const terrain=new THREE.Mesh(new THREE.PlaneGeometry(4000,4000),new THREE.MeshStandardMaterial({color:0x1c2218,roughness:1})); terrain.rotation.x=-Math.PI/2; terrain.position.y=-0.08; site.add(terrain);
  // reflective forecourt
  const fcShader={ name:'FloorShader', uniforms:{ color:{value:null}, tDiffuse:{value:null}, textureMatrix:{value:null}, tTiles:{value:tileTex}, uAmb:{value:0.09}, uRefl:{value:1.0}, uBlur:{value:0.006}, uFogC:{value:new THREE.Color(0x0a1226)}, uFogD:{value:0.0016}, uAmbCol:{value:new THREE.Color(0.5,0.6,0.9)} },
    vertexShader:`uniform mat4 textureMatrix; varying vec4 vUv; varying vec2 vXY; varying vec3 vW; void main(){ vUv=textureMatrix*vec4(position,1.); vXY=position.xy; vec4 wp=modelMatrix*vec4(position,1.); vW=wp.xyz; gl_Position=projectionMatrix*viewMatrix*wp; }`,
    fragmentShader:`uniform vec3 color; uniform sampler2D tDiffuse; uniform sampler2D tTiles; uniform float uAmb,uRefl,uBlur,uFogD; uniform vec3 uFogC,uAmbCol; varying vec4 vUv; varying vec2 vXY; varying vec3 vW;
      void main(){ vec2 tuv=vXY/3.0; vec3 tile=texture2D(tTiles,tuv).rgb; vec2 nz=texture2D(tTiles,tuv*0.37+0.2).gb-0.5; vec4 uv=vUv;
        vec3 refl=vec3(0.); float tw=0.; for(int i=0;i<14;i++){ float a=float(i)*2.39996; float r=sqrt(float(i)+0.5)/3.7; vec2 o=vec2(cos(a),sin(a)*2.4)*r*uBlur+nz*0.004; refl+=texture2DProj(tDiffuse,vec4(uv.xy+o*uv.w,uv.z,uv.w)).rgb; tw+=1.; } refl/=tw;
        vec3 V=normalize(cameraPosition-vW); float f=pow(1.-clamp(V.y,0.,1.),3.5); float fres=0.30+0.65*f;
        vec3 col=tile*uAmb*uAmbCol+refl*fres*uRefl*(0.55+0.45*tile.r*2.0);
        float d=length(cameraPosition-vW); float ff=1.-exp(-uFogD*uFogD*d*d); col=mix(col,uFogC,ff); gl_FragColor=vec4(col,1.); }` };
  const floorGeo=new THREE.PlaneGeometry(130,110);
  const floor=new Reflector(floorGeo,{textureWidth:Math.round(W*0.5),textureHeight:Math.round(H*0.5),clipBias:0.003,shader:fcShader,multisample:0});
  floor.rotation.x=-Math.PI/2; floor.position.set(0,0.0,-10); site.add(floor);
  tileTex.repeat.set(1,1);

  // lawn / planting patches
  const lawnTex=canvasTex(512,512,(g,w,h)=>{ g.fillStyle='#2f4a24'; g.fillRect(0,0,w,h); for(let i=0;i<9000;i++){ g.fillStyle=`rgba(${20+R()*40|0},${50+R()*60|0},${15+R()*25|0},0.5)`; g.fillRect(R()*w,R()*h,2,5);} },{repeat:true}); lawnTex.repeat.set(30,30);
  const lawnMat=new THREE.MeshStandardMaterial({map:lawnTex,roughness:1,color:0x8aa070});
  const patch=(x,z,w,d)=>{ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),lawnMat); m.rotation.x=-Math.PI/2; m.position.set(x,0.04,z); site.add(m); };
  patch(-45,22,26,50); patch(40,16,30,38); patch(-28,48,70,10); patch(36,48,50,10); patch(-35,-35,60,60); patch(2,-34,16,40);
  // road + parking + paths
  const asphalt=new THREE.MeshStandardMaterial({color:0x17181a,roughness:0.9});
  const road=new THREE.Mesh(new THREE.PlaneGeometry(2400,15),asphalt); road.rotation.x=-Math.PI/2; road.position.set(0,0.03,70); site.add(road);
  const paint=new THREE.MeshBasicMaterial({color:0xbfbfb0});
  for(let i=-60;i<60;i++){ const m=new THREE.Mesh(new THREE.PlaneGeometry(3,0.16),paint); m.rotation.x=-Math.PI/2; m.position.set(i*8,0.04,70); site.add(m); }
  // parking bays
  const park=new THREE.Mesh(new THREE.PlaneGeometry(60,6.5),new THREE.MeshStandardMaterial({color:0x242426,roughness:0.9})); park.rotation.x=-Math.PI/2; park.position.set(-10,0.035,59.5); site.add(park);
  for(let i=0;i<=12;i++){ const m=new THREE.Mesh(new THREE.PlaneGeometry(0.1,5),paint); m.rotation.x=-Math.PI/2; m.position.set(-40+i*5,0.045,59.5); site.add(m); }
  const pathMat=new THREE.MeshStandardMaterial({color:0x7a7367,roughness:0.85,map:tileTex});
  const pathAt=(x0,z0,x1,z1,w)=>{ const len=Math.hypot(x1-x0,z1-z0); const m=new THREE.Mesh(new THREE.PlaneGeometry(w,len),pathMat); m.rotation.x=-Math.PI/2; m.rotation.z=Math.atan2(x1-x0,z1-z0)*-1+Math.PI; m.position.set((x0+x1)/2,0.05,(z0+z1)/2); site.add(m); };
  const doorX=(X(380)+X(428))/2, door2X=(X(600)+X(632))/2;
  pathAt(doorX,3.5,doorX,56,3.6); pathAt(door2X,3.5,door2X,56,3.6); pathAt(30,4,30,-36,3.2); pathAt(30,-34,-6,-34,3.2);
  // bollards
  const bolG=new THREE.CylinderGeometry(0.1,0.1,0.8,10); const bolMat=new THREE.MeshStandardMaterial({color:0x2a2a2c,metalness:0.6,roughness:0.4});
  function bollard(x,z,start){ const m=new THREE.Mesh(bolG,bolMat); m.position.set(x,0.4,z); site.add(m); const cap=addMat(WARM_SOFT,0); const c=new THREE.Mesh(new THREE.BoxGeometry(0.2,0.05,0.2),cap); c.position.set(x,0.78,z); site.add(c); onCue(start,2.5,v=>{cap.color.copy(WARM_SOFT).multiplyScalar(v*3.2);}); spriteGlow(site,T_SPR,1.0,x,0.75,z,start,2.5,0.28); pool(site,2.6,2.6,x,z,start,2.5,0.16); }
  for(let z=9;z<=54;z+=9){ bollard(doorX-2.2,z,4.0+z*0.04); bollard(doorX+2.2,z,4.2+z*0.04); bollard(door2X-2.2,z,4.0+z*0.04); bollard(door2X+2.2,z,4.2+z*0.04); }
  for(let z=0;z>-36;z-=8){ bollard(28.2,z,34+(2-z)*0.12); }

  // perimeter wall with piers
  const wallM=new THREE.MeshStandardMaterial({color:0xb7a789,roughness:0.9,map:plasterTex});
  const pw=(x0,z0,x1,z1)=>{ const len=Math.hypot(x1-x0,z1-z0); const m=new THREE.Mesh(new THREE.BoxGeometry(0.35,1.7,len),wallM); m.position.set((x0+x1)/2,0.85,(z0+z1)/2); m.rotation.y=Math.atan2(x1-x0,z1-z0); site.add(m); };
  pw(-62,52,-8,52); pw(8,52,62,52); pw(-62,52,-62,-62); pw(62,52,62,-62); pw(-62,-62,62,-62);
  for(let x=-62;x<=62;x+=14){ if(Math.abs(x)<10) continue; const p=new THREE.Mesh(new THREE.BoxGeometry(0.8,2.2,0.8),wallM); p.position.set(x,1.1,52); site.add(p); const cap=addMat(WARM_SOFT,0); const c=new THREE.Mesh(new THREE.BoxGeometry(0.4,0.08,0.4),cap); c.position.set(x,2.26,52); site.add(c); onCue(1,3,v=>{cap.color.copy(WARM_SOFT).multiplyScalar(v*4.5);}); spriteGlow(site,T_SPR,3.2,x,2.2,52.5,1,3,0.45); }
  for(const gx of [-8,8]){ const p=new THREE.Mesh(new THREE.BoxGeometry(1.2,3.2,1.2),wallM); p.position.set(gx,1.6,52); site.add(p); const cap=addMat(WARM_SOFT,0); const c=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.1,0.5),cap); c.position.set(gx,3.26,52); site.add(c); onCue(1.5,3,v=>{cap.color.copy(WARM_SOFT).multiplyScalar(v*5.5);}); spriteGlow(site,T_SPR,4,gx,3.1,52.6,1.5,3,0.6); }

  // street lamps (cool-warm sodium) along road
  const poleM=new THREE.MeshStandardMaterial({color:0x303236,metalness:0.7,roughness:0.5});
  for(let x=-300;x<=300;x+=30){ const p=new THREE.Mesh(new THREE.CylinderGeometry(0.1,0.14,9,8),poleM); p.position.set(x,4.5,63.5); site.add(p); const arm=new THREE.Mesh(new THREE.BoxGeometry(0.1,0.1,2.6),poleM); arm.position.set(x,9,64.8); site.add(arm);
    const lm=addMat(new THREE.Color(1.0,0.78,0.5),0); const l=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.12,0.9),lm); l.position.set(x,8.9,66); site.add(l); const st=0.2+Math.abs(x)*0.003; onCue(st,2.5,v=>{lm.color.set(1.0,0.78,0.5).multiplyScalar(v*6);});
    spriteGlow(site,T_SPR,6,x,8.8,66,st,2.5,0.5,new THREE.Color(1.0,0.72,0.42)); pool(site,22,14,x,0,st,2.5,0.34,new THREE.Color(1.0,0.72,0.42)).position.z=66; }

  /* -------------------------------------------------------- vegetation */
  // palms
  const frondTex=canvasTex(256,64,(g,w,h)=>{ g.clearRect(0,0,w,h); g.strokeStyle='#fff'; g.lineWidth=2; g.beginPath(); g.moveTo(0,h/2); g.lineTo(w,h/2); g.stroke(); g.lineWidth=2.2; for(let i=4;i<w-6;i+=5){ const l=(h/2-2)*(1-i/w*0.75); g.beginPath(); g.moveTo(i,h/2); g.lineTo(i+10,h/2-l); g.moveTo(i,h/2); g.lineTo(i+10,h/2+l); g.stroke(); } },{srgb:false});
  const palmMatLeaf=new THREE.MeshStandardMaterial({color:0x2d4a22,alphaMap:frondTex,alphaTest:0.4,side:THREE.DoubleSide,roughness:0.8});
  function frondGeom(){ const L=3.6, seg=10, wd=1.1; const pos=[],uv=[],idx=[]; for(let i=0;i<=seg;i++){ const t=i/seg; const x=t*L, y=Math.sin(t*1.7)*0.6*L*0.35 - t*t*L*0.35; for(const s of [-1,1]){ pos.push(x,y,s*wd*0.5*(1-t*0.4)); uv.push(t,s<0?0:1);} if(i<seg){ const a=i*2; idx.push(a,a+1,a+2,a+1,a+3,a+2);} } const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2)); g.setIndex(idx); g.computeVertexNormals(); return g; }
  const crown=[]; const fg=frondGeom(); for(let i=0;i<13;i++){ const g=fg.clone(); g.rotateY(i/13*Math.PI*2+R()*0.3); g.rotateZ(0); crown.push(g); } const crownGeo=mergeGeometries(crown);
  const trunkGeo=new THREE.CylinderGeometry(0.22,0.34,1,8); trunkGeo.translate(0,0.5,0);
  const palmPos=[]; const addPalm=(x,z,h=7+R()*5)=>palmPos.push([x,z,h]);
  for(let x=-120;x<=120;x+=9+R()*3) addPalm(x,55.5+R()*1.5);
  for(let x=-56;x<=-24;x+=9) addPalm(x,22+R()*20); for(let z=-50;z<=40;z+=11) { addPalm(-58,z); addPalm(58,z+3);} for(let x=50;x<=56;x+=11) addPalm(x,10+R()*24);
  for(let x=-44;x<=20;x+=11) addPalm(x,-30-R()*18);
  for(let x=-300;x<=300;x+=14) if(Math.abs(x)>70) addPalm(x,50+R()*4); for(let i=0;i<70;i++) addPalm(-400+R()*800,-60-R()*260);
  const trunks=new THREE.InstancedMesh(trunkGeo,new THREE.MeshStandardMaterial({color:0x5b4b3a,roughness:0.95}),palmPos.length); const crowns=new THREE.InstancedMesh(crownGeo,palmMatLeaf,palmPos.length); const dm=new THREE.Object3D();
  palmPos.forEach(([x,z,h],i)=>{ dm.position.set(x,0,z); dm.scale.set(1,h,1); dm.rotation.set(0,R()*6,(R()-.5)*0.08); dm.updateMatrix(); trunks.setMatrixAt(i,dm.matrix); const s=0.85+R()*0.5; dm.position.set(x,h,z); dm.scale.set(s,s,s); dm.rotation.set(0,R()*6,0); dm.updateMatrix(); crowns.setMatrixAt(i,dm.matrix); });
  site.add(trunks,crowns);
  // palm uplights (near site only)
  palmPos.filter(p=>Math.abs(p[0])<75&&p[1]>-50&&p[1]<56).forEach(([x,z,h],i)=>{ const st=40+R()*5; spriteGlow(site,T_BEAM,3.2,x,3.5,z,st,4,0.2,WARM_SOFT,8); pool(site,3.4,3.4,x,z,st,3,0.5); });
  // planter grass (instanced tufts)
  const tufts=planters.reduce((a,p)=>a+Math.round(p.w*p.d*38),0); const grass=new THREE.InstancedMesh(grassGeo,new THREE.MeshStandardMaterial({color:0x6f8a3a,emissive:new THREE.Color(0,0,0),roughness:0.7,side:THREE.DoubleSide}),tufts); let gi=0; const gp=new THREE.Object3D();
  const planterWorld=[]; planters.forEach(p=>{ const wp=new THREE.Vector3(p.x,p.y,p.z); p.parent.localToWorld(wp); const q=new THREE.Quaternion(); p.parent.getWorldQuaternion(q); const n=Math.round(p.w*p.d*38); for(let i=0;i<n;i++){ const lx=(R()-.5)*(p.w-0.2), lz=(R()-.5)*(p.d-0.2); const v=new THREE.Vector3(lx,0,lz).applyQuaternion(q).add(wp); gp.position.copy(v); gp.rotation.set((R()-.5)*0.6,R()*6,(R()-.5)*0.6); const s=0.6+R()*0.9; gp.scale.set(1.3,s,1.3); gp.updateMatrix(); grass.setMatrixAt(gi++,gp.matrix);} });
  site.add(grass); const grassStart=planters[0]?.start||34; onCue(grassStart,4,v=>{ grass.material.emissive.set(0.55,0.5,0.15).multiplyScalar(v*0.55); });
  // distant context: dark villas + city glow dots
  const bx=new THREE.BoxGeometry(1,1,1); const far=new THREE.InstancedMesh(bx,new THREE.MeshStandardMaterial({color:0x0d0f14,roughness:1}),200); for(let i=0;i<200;i++){ const a=R()*Math.PI*2, r=240+R()*700; const w=8+R()*12,d=8+R()*12,h=4+R()*8; dm.position.set(Math.cos(a)*r,h/2,-Math.abs(Math.sin(a))*r*0.9+ (Math.sin(a)>0?260+R()*400:0)); dm.scale.set(w,h,d); dm.rotation.set(0,R()*3,0); dm.updateMatrix(); far.setMatrixAt(i,dm.matrix);} site.add(far);
  const dots=[]; for(let i=0;i<650;i++){ const a=R()*Math.PI*2, r=200+R()*1200; dots.push(Math.cos(a)*r,1+R()*14,Math.sin(a)*r); } const dg=new THREE.BufferGeometry(); dg.setAttribute('position',new THREE.Float32BufferAttribute(dots,3)); const dMat=new THREE.PointsMaterial({color:0xffc88a,size:1.7,sizeAttenuation:false,transparent:true,opacity:0.0,depthWrite:false,blending:THREE.AdditiveBlending}); const pts=new THREE.Points(dg,dMat); site.add(pts); onCue(0.5,6,v=>{dMat.opacity=0.55*v;});

  /* ------------------------------------------------------------ post */
  const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
  const composer=new EffectComposer(renderer,rt); composer.setSize(W,H);
  composer.addPass(new RenderPass(scene,camera));
  const bloom=new UnrealBloomPass(new THREE.Vector2(W,H),0.85,0.75,0.82); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const gradeU={uTime:{value:0},uFade:{value:1},uSeed:{value:0}};
  composer.addPass(new ShaderPass({uniforms:{tDiffuse:{value:null},...gradeU},vertexShader:`varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform sampler2D tDiffuse; uniform float uFade,uSeed; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb; float l=dot(c,vec3(.2126,.7152,.0722));
        c=mix(vec3(l),c,1.08); c=pow(c,vec3(1.0,1.02,1.06)); // gentle teal in shadows
        c+= (vec3(.012,.02,.035))*(1.-smoothstep(0.,.35,l)); c*=mix(vec3(1.),vec3(1.05,1.0,.93),smoothstep(.3,.9,l));
        c=smoothstep(0.,1.,c)*0.35+c*0.65; vec2 q=vUv-.5; float v=1.-dot(q,q)*0.95; c*=v;
        c+= (h(vUv*vec2(1920.,1080.)+uSeed)-.5)*0.022; c*=uFade; gl_FragColor=vec4(c,1.); }`}));

  /* ------------------------------------------------ camera director */
  const V=(x,y,z)=>new THREE.Vector3(x,y,z);
  // shots: [t0,t1, posKeys, targetKeys]
  const shots=[
    { t0:0, t1:7.4, pos:[V(150,175,215),V(125,150,185),V(92,118,150),V(60,92,118)], tgt:[V(0,6,-4),V(0,6,-4),V(0,5,0),V(0,5,2)] },
    { t0:7.4, t1:15.4, pos:[V(48,66,112),V(34,38,80),V(20,22,58),V(8,12,40)], tgt:[V(0,5,0),V(0,6,2),V(0,6,2),V(0,5,0)] },
    { t0:15.4, t1:24.4, orbit:{c:V(0,4,-8),r0:92,r1:78,y0:34,y1:48,a0:0.42,a1:2.55,ty:4} },
    { t0:24.4, t1:32.4, pos:[V(-34,3.6,19),V(-18,3.4,19),V(-2,3.4,18.5),V(14,3.7,18)], tgt:[V(-20,4.6,0),V(-4,4.8,0),V(10,5,0),V(24,5,0)] },
    { t0:32.4, t1:39.4, pos:[V(36,3.0,8),V(34,3.1,-4),V(33,3.4,-18),V(32,3.8,-32)], tgt:[V(22,4,-6),V(22,4.2,-16),V(22,4.4,-26),V(22,4.6,-36)] },
    { t0:39.4, t1:46.4, pos:[V(-8,6,38),V(-5,13,24),V(-1,22,8),V(3,32,-10)], tgt:[V(-4,5,0),V(-2,6,-4),V(0,4,-16),V(3,2,-30)] },
    { t0:46.4, t1:53.4, pos:[V(34,5.5,-12),V(38,6,-1),V(40,7,14),V(34,10,34)], tgt:[V(22,5,-12),V(14,5,-2),V(4,5,0),V(-4,5,0)] },
    { t0:53.4, t1:60.0, pos:[V(16,9,46),V(26,24,76),V(42,48,112),V(62,80,150)], tgt:[V(0,5,0),V(0,5,-2),V(0,4,-6),V(0,3,-8)] },
  ];
  const shotCache=shots.map(s=>{ if(s.pos){ return {pc:new THREE.CatmullRomCurve3(s.pos,false,'centripetal'),tc:new THREE.CatmullRomCurve3(s.tgt,false,'centripetal')}; } return {}; });
  const easeMix=u=>{ const s=u*u*(3-2*u); return lerp(u,s,0.45); };
  function sample(curve,u){ if(u<=0){ const p=curve.getPoint(0), q=curve.getPoint(0.01); return p.clone().addScaledVector(q.sub(p),u/0.01); } if(u>=1){ const p=curve.getPoint(1), q=curve.getPoint(0.99); return p.clone().addScaledVector(p.clone().sub(q),(u-1)/0.01); } return curve.getPoint(u); }
  function shotPose(si,T){ const s=shots[si]; const u0=(T-s.t0)/(s.t1-s.t0); const u=u0<=0?u0:u0>=1?u0:easeMix(u0); let pos,tgt;
    if(s.orbit){ const o=s.orbit; const k=clamp(u,-0.1,1.1); const a=lerp(o.a0,o.a1,k), r=lerp(o.r0,o.r1,k), y=lerp(o.y0,o.y1,k); pos=V(o.c.x+Math.sin(a)*r,y,o.c.z+Math.cos(a)*r); tgt=V(o.c.x,o.ty,o.c.z); }
    else { pos=sample(shotCache[si].pc,u); tgt=sample(shotCache[si].tc,u); }
    // gimbal drift + very light handheld-like air turbulence
    pos.x+=Math.sin(T*0.63+si)*0.07; pos.y+=Math.sin(T*0.81+si*2)*0.05; pos.z+=Math.sin(T*0.47+si*3)*0.07; tgt.y+=Math.sin(T*0.5+si)*0.05; return {pos,tgt,u0}; }

  function applyPose(p,T,prevPose){ camera.position.copy(p.pos); camera.up.set(0,1,0); camera.lookAt(p.tgt); // banking from lateral acceleration proxy
    const roll=Math.sin(T*0.35)*0.0035; camera.rotateZ(roll); camera.updateMatrixWorld(); }

  function setTime(T){ // sky, light, fog, exposure
    const night=0.12+0.88*smooth(T/38); skyU.uNight.value=night;
    const hz=new THREE.Color().setRGB(lerp(.085,.012,night),lerp(.12,.026,night),lerp(.27,.085,night)).multiplyScalar(0.8); scene.fog.color.copy(hz); fcShader.uniforms.uFogC.value.copy(hz); floor.material.uniforms.uFogC.value.copy(hz);
    hemi.intensity=lerp(0.62,0.36,night); moon.intensity=lerp(0.9,1.25,night); moon.color.setRGB(0.55,0.65,0.9);
    renderer.toneMappingExposure=lerp(1.05,1.25,night);
    // global warm life: floor ambient grows with all lights; reflectivity higher at night
    floor.material.uniforms.uAmb.value=lerp(0.06,0.11,night); floor.material.uniforms.uRefl.value=lerp(0.65,0.95,night);
    scene.environmentIntensity=lerp(0.55,0.25,night);
    for(const u of updaters) u(T);
    // floor receives ambient from all lights: raise gradually (simulate light bounce on paving)
    const lit=smooth((T-9)/30); floor.material.uniforms.uAmbCol.value.setRGB(lerp(0.45,0.7,lit),lerp(0.55,0.62,lit),lerp(0.9,0.6,lit)); floor.material.uniforms.uAmb.value+=0.03*lit;
  }

  function renderPose(T,pose,fade=1){ setTime(T); applyPose(pose,T); gradeU.uFade.value=fade; gradeU.uSeed.value=(T*977.7)%100; composer.render(); }
  const mix=document.createElement('canvas'); mix.width=W; mix.height=H; const mg=mix.getContext('2d');
  const DW=0.25;
  function frameAt(T,q=0.96){
    let si=shots.findIndex(s=>T>=s.t0&&T<s.t1); if(si<0) si=shots.length-1;
    const fade=Math.min(smooth(T/0.8),smooth((60-T)/1.4));
    for(let i=1;i<shots.length;i++){ const b=shots[i].t0; if(T>=b-DW&&T<b+DW){ const al=smooth((T-(b-DW))/(2*DW));
        renderPose(T,shotPose(i,T),fade); mg.globalAlpha=1; mg.drawImage(renderer.domElement,0,0);
        renderPose(T,shotPose(i-1,T),fade); mg.globalAlpha=1-al; mg.drawImage(renderer.domElement,0,0); mg.globalAlpha=1; return mix.toDataURL('image/jpeg',q); } }
    renderPose(T,shotPose(si,T),fade); return renderer.domElement.toDataURL('image/jpeg',q); }
  window.__api={ renderer, camera, shots, shotPose, renderPose, setTime, composer, frameAt };
  return window.__api;
}
