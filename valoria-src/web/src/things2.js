// more working parts: cloth that throws, ropes, iron wheels, light, bronze, a floor to remember, black water
import * as THREE from 'three'; import {S,V3,U} from './world.js'; import * as P from './phys.js'; import {single} from './kit.js'; import {emit,ink,spark} from './fx.js'; import * as A from './audio.js'; import {stone,bm} from './mason.js';
const h2=Math.PI/2,T=new V3(),DV=[[0,1],[1,0],[0,-1],[-1,0]];
export function more_(W,{wp,reg,g_,later,near,M,dyn}){
 // stretched cloth on four poles
 W.bounce=(x,y,z,w,d,v,o={})=>{
  const b=P.addBox(x-w/2,y-.12,z-d/2,x+w/2,y,z+d/2,{nograb:1,novault:1,nowall:1,norun:1,trap:1,bounce:v}),leg=o.leg||9;
  for(const q of[-1,1])for(const e of[-1,1])M.B(x+q*(w/2+.05),y-leg,z+e*(d/2+.05),.13,leg+.35,.13,'plank',{nophys:1,c:.01});
  const u=wp(x,y,z),k=o.m||'clr'; let me=null;
  later(()=>{ const g=stone(w,.03,d,k,k,false); me=g.children[0]; me.geometry=new THREE.PlaneGeometry(w,d,10,10).rotateX(-h2); const uv=me.geometry.attributes.uv; for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*w/2,uv.getY(i)*d/2); if(Array.isArray(me.material))me.material=me.material[0]; me.material.side=THREE.DoubleSide; me.position.y=0; g.rotation.y=P.X.q*h2; g.position.set(...u); g_(g); });
  return reg({k:'bounce',b,a:0,t:0,reset(){b.hit=0;this.a=0;},step(dt){
   if(b.hit){b.hit=0;this.a=1;this.t=0;A.snd('roll',T.set(...u),1.6);} if(!me)return; this.t+=dt;
   const amp=(this.a?Math.exp(-this.t*3.2)*Math.cos(this.t*17):0)*.62+.10; if(this.am==amp)return; this.am=amp;
   const p=me.geometry.attributes.position; for(let i=0;i<p.count;i++){ const X=p.getX(i)/(w/2),Q=p.getZ(i)/(d/2); p.setY(i,-amp*(1-X*X)*(1-Q*Q)); } p.needsUpdate=true; me.geometry.computeVertexNormals(); }}); };
 // a rope to slide down
 W.rope=(a,b,o={})=>{
  const u=wp(...a),v=wp(...b),sag=o.sag??.5,pt=t=>new V3(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t-sag*4*t*(1-t),u[2]+(v[2]-u[2])*t);
  const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([0,.2,.4,.6,.8,1].map(pt)),24,.028,6),new THREE.MeshStandardMaterial({color:0x7a5c38,roughness:.95,emissive:0x2a1c0c,emissiveIntensity:.5})); m.castShadow=true; g_(m);
  return reg({k:'rope',a:u,b:v,sag,reset(){},step(dt,R_){ const p=R_.pl;
   if(p.st=='ground'&&Math.hypot(p.p.x-u[0],p.p.z-u[2])<1.35&&u[1]-p.p.y<3.4&&u[1]-p.p.y>1){ R_.prompt='F|slide down'; if(R_.use){R_.use=0;p.rope(this);A.snd('bar',p.p);} }
   if(p.st=='zip'&&p.rp===this&&Math.random()<dt*24)spark({x:p.p.x,y:p.p.y+2,z:p.p.z},1); }}); };
 // iron wheels that turn, lying flat or standing up
 W.gear=(x,y,z,r,o={})=>{
  const g=new THREE.Group(),i=single(o.k||'gear'+(o.n||0)),base=P.X.q*h2; i.scale.set(r*2,r*2*(o.th||.8),r*2); if(W.mach)i.traverse(m=>{ if(m.isMesh){ m.material.color.setRGB(4.6,3.5,2.5); m.material.metalness=.30; m.material.roughness=.7; } }); if(o.k)i.rotation.y=h2; else if(o.flat)i.rotation.x=h2; else if(o.up)i.rotation.z=h2; g.add(i); g.position.set(...wp(x,y,z)); g.rotation.order='YXZ'; g.rotation.y=base; g_(g);
  return reg({k:'gear',reset(){},step(dt,R_){ const a=(o.t?o.t():R_.t)*(o.sp||.3)+(o.ph||0); if(o.flat)g.rotation.z=a; else if(o.up)g.rotation.x=a; else g.rotation.y=base+a; }}); };
 // brass dishes that throw a beam on. d: 0 ahead, 1 to +x, 2 back, 3 to -x. D_: [x,z,wanted d,presses needed]
 W.light=(src,dir,D_,rec,door)=>{
  const gold=new THREE.MeshStandardMaterial({color:0xc9973e,metalness:1,roughness:.22,envMapIntensity:1.1,emissive:0x5a3208,emissiveIntensity:.07,side:THREE.DoubleSide});
  const X={...P.X},W_=(x,y,z)=>{const s={...P.X};Object.assign(P.X,X);const u=wp(x,y,z);Object.assign(P.X,s);return u;};
  const ba=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uNz:U.uNz,uT:U.uT},vertexShader:'varying vec3 n,p,w;void main(){vec4 q=modelViewMatrix*vec4(position,1.);p=q.xyz;n=normalize(normalMatrix*vec3(normal.xy,0.));w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*q;}',fragmentShader:'varying vec3 n,p,w;uniform sampler2D uNz;uniform float uT;void main(){float a=pow(abs(dot(normalize(n),normalize(p))),3.);float d=texture2D(uNz,w.xz*.35+vec2(uT*.02,w.y*.4)).r;gl_FragColor=vec4(vec3(1.3,.78,.34)*a*(.10+.26*d),1.);}'}),bc=new THREE.MeshBasicMaterial({color:new THREE.Color(2.4,1.5,.7),transparent:true,opacity:.8,blending:THREE.AdditiveBlending,depthWrite:false}),seg=[];
  for(let i=0;i<D_.length+1;i++){ const g=new THREE.Group(); g.add(new THREE.Mesh(new THREE.CylinderGeometry(.10,.10,1,10,1,true).rotateX(h2),ba),new THREE.Mesh(new THREE.CylinderGeometry(.013,.013,1,6).rotateX(h2),bc)); g_(g); seg.push(g); }
  const H=1.45,L_=D_.map(([x,z,want,n])=>{ M.site.cyl(x,z,.34,0,.95,'mar',{prof:[[1.3,0],[1.3,.12],[.8,.2],[.8,.85],[1.15,.92],[1.15,1]],n:18}); const g=new THREE.Group(),c=new THREE.Mesh(new THREE.SphereGeometry(.62,36,14,0,6.2832,0,.86).rotateX(-h2).translate(0,0,.46),gold),r=new THREE.Mesh(new THREE.TorusGeometry(.47,.035,8,30),bm); c.position.y=r.position.y=.5; g.add(c,r); g.position.set(...wp(x,.95,z)); g_(g); return{x,z,want,d0:((want-n)%4+4)%4,d:0,g,a:0}; });
  const q=reg({k:'light',L:L_,reset(dn){ L_.forEach(m=>{m.d=dn?m.want:m.d0;m.a=m.d;}); this.dn=!!dn; this.h=dn?1:0; },step(dt,R_){
   for(const m of L_){ const w=W_(m.x,0,m.z); if(!this.dn&&near(R_.pl.p,w,1.7)){ R_.prompt='F|turn the dish'; if(R_.use){R_.use=0;m.d=(m.d+1)%4;A.snd('plate',T.set(...w),.7);} } let e=m.d-m.a; if(e<-2)e+=4; m.a+=e*Math.min(1,dt*9); if(m.a>=4)m.a-=4; m.g.rotation.y=(X.q+m.a)*h2; }
   let p=[src[0],src[1]],d=dir,n=0,hit=false; const used=new Set();
   while(n<seg.length){ const v=DV[d]; let bt=40,to=null;
    for(const m of L_){ if(used.has(m))continue; const dx=m.x-p[0],dz=m.z-p[1],t=dx*v[0]+dz*v[1]; if(t>.3&&Math.abs(dx*v[1]-dz*v[0])<.5&&t<bt){bt=t;to=m;} }
    { const dx=rec[0]-p[0],dz=rec[1]-p[1],t=dx*v[0]+dz*v[1]; if(t>.3&&Math.abs(dx*v[1]-dz*v[0])<.6&&t<bt){bt=t;to=null;hit=true;} }
    if(!to&&!hit){ const a=W_(p[0]+v[0]*.6,H,p[1]+v[1]*.6),b=W_(p[0]+v[0]*30,H,p[1]+v[1]*30); bt=Math.max(1,30*P.ray({x:a[0],y:a[1],z:a[2]},{x:b[0],y:b[1],z:b[2]})); }
    const a=W_(p[0],H,p[1]),b=W_(p[0]+v[0]*bt,H,p[1]+v[1]*bt),g=seg[n++]; g.visible=true; g.position.set((a[0]+b[0])/2,a[1],(a[2]+b[2])/2); g.scale.set(1,1,bt); g.rotation.y=Math.atan2(b[0]-a[0],b[2]-a[2]);
    if(!to)break; used.add(to); p=[to.x,to.z]; d=to.d; }
   for(let i=n;i<seg.length;i++)seg[i].visible=false; this.h=hit?Math.min(1,this.h+dt*1.6):0; if(this.h>=1&&!this.dn){this.dn=true;A.snd('end');} if(rec[2])rec[2].t=hit||this.dn?1:0; if(door)door.set(this.dn?1:0); }}); return q; };
 // bronze that remembers a tune. at: [x,z,turn], S: the tune, pl: where to stand to hear it
 W.bells=(at,S_,door,pl)=>{
  const F=[196,247,294,370,440],w=wp(...pl); const B_=at.map(([x,z,ry],i)=>{ const c=Math.cos(ry),s=Math.sin(ry); for(const q of[-1,1])M.B(x+c*q*.85,0,z-s*q*.85,.14,2.5,.14,'plank',{c:.02}); M.B(x,2.45,z,Math.abs(c)*1.9+.16,.16,Math.abs(s)*1.9+.16,'plank',{nophys:1,c:.02}); const g=new THREE.Group(),r=.74-.07*i,m=new THREE.MeshStandardMaterial({color:0xa8702c,metalness:1,roughness:.3,envMapIntensity:.9,emissive:0xff8a2a,emissiveIntensity:0}); const a=new THREE.Mesh(new THREE.CylinderGeometry(r,r*.96,.07,40).rotateX(h2),m),k=new THREE.Mesh(new THREE.SphereGeometry(r*.28,20,12).scale(1,1,.5),m); a.position.y=k.position.y=-r-.2; g.add(a,k); g.position.set(...wp(x,2.45,z)); g.rotation.order='YXZ'; g.rotation.y=P.X.q*h2+ry; g_(g); return{w:wp(x,0,z),g,m,f:F[i],s:0}; });
  return reg({k:'bells',B:B_,r:0,i:0,t:-1,reset(d){this.r=d?3:0;this.i=0;this.t=-1;this.go=0;this.p=0;},ring(i,v=1){const b=B_[i];b.s=1;b.m.emissiveIntensity=1.6;A.gong(b.f,T.set(...b.w),v);},ready(){return this.go&&this.t<0;},step(dt,R_){
   for(const b of B_){ b.s*=1-Math.min(1,dt*1.1); b.g.rotation.x=Math.sin(R_.t*7)*.16*b.s; b.m.emissiveIntensity*=1-Math.min(1,dt*2.6); }
   const n=this.r+S_.length-2,dn=this.r>=3; if(door)door.set(dn?1:0); if(dn)return; if(!this.go){ if(near(R_.pl.p,w,3)){this.go=1;this.t=.6;this.p=0;} return; }
   if(this.t>=0){ this.t-=dt; if(this.t<0){ if(this.p<n){this.ring(S_[this.p++]);this.t=.72;} else this.i=0; } return; }
   let at_=false; B_.forEach((b,i)=>{ if(!near(R_.pl.p,b.w,1.5))return; at_=true; R_.prompt='F|strike it'; if(R_.use){ R_.use=0; this.ring(i,1.2); if(S_[this.i]==i){ if(++this.i>=n){ this.r++; this.i=0; this.p=0; A.snd(this.r>=3?'end':'ok'); this.t=this.r>=3?-1:1.5; } } else { this.i=0; this.p=0; this.t=1.2; A.snd('free'); ink(R_.pl.p,8); } } });
   if(!at_&&near(R_.pl.p,w,1.1)){ R_.prompt='F|hear it again'; if(R_.use){R_.use=0;this.t=.3;this.p=0;this.i=0;} } }}); };
 // a floor that must be remembered: the true stones glow, then go dark
 W.path=(tiles,w0)=>{
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{k:{value:0},uT:U.uT},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;uniform float k,uT;void main(){vec2 d=min(v,1.-v);float a=smoothstep(.16,.0,min(d.x,d.y))*.9+.22;gl_FragColor=vec4(vec3(.22,.55,1.35)*a*k*(.85+.15*sin(uT*3.)),1.);}'});
  for(const[x,y,z,s]of tiles){ const o=new THREE.Mesh(new THREE.PlaneGeometry(s,s).rotateX(-h2),m); o.position.set(...wp(x,y+.025,z)); o.renderOrder=3; g_(o); } const c=wp(...w0);
  return reg({k:'path',t:0,reset(d){this.t=0;this.seen=0;this.dn=!!d;},step(dt,R_){ const inn=near(R_.pl.p,c,3.6,2.5); if(inn&&!this.seen){this.seen=1;this.t=5.5;A.snd('stand');} if(inn&&this.t<=0){ R_.prompt='F|see it again'; if(R_.use){R_.use=0;this.t=5;A.snd('stand');} } this.t=Math.max(0,this.t-dt); const g=this.dn?0:Math.max((R_.guide.falls[this.z]||0)>=2?.55:0,Math.min(1,this.t)),u=m.uniforms.k; u.value+=(g-u.value)*Math.min(1,dt*5); }}); };
 // black water under a room: whoever falls in does not come up
 W.pool=y=>{ const u=wp(0,y,0); return reg({k:'pool',reset(){},step(dt,R_){ const p=R_.pl.p; if(R_.cur==this.z&&p.y<u[1]-1.2&&R_.pl.st!='dead'){ A.snd('land',p,2); for(let i=0;i<3;i++)emit({x:p.x,y:u[1],z:p.z},{n:14,l:.9,s:.08,s1:.3,r:.5,v:[0,3.2,0],g:9,c:[.3,.42,.5],o:.4}); R_.pl.die('fall'); } }}); };
 return W; }
