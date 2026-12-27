import {Site} from './build.js'; import * as P from './phys.js'; import * as THREE from 'three'; import {S} from './world.js';
// a practice ground: every move once
export async function course(){ const s=new Site();
 s.box(0,-6,0,10,6,14,'sand',{top:'floor'}); s.box(0,0,2,4,.9,.6,'mar'); // vault
 s.box(-5.6,-6,22,1,16,30,'byz');              // the wall to run along
 s.box(0,-6,27,8,6,10,'sand',{top:'floor'});      // 15 m further on; middle stone below
 s.box(-1,-6,14,4,5.0,2.5,'old');
 s.box(0,0,35,8,3.6,6,'sand',{top:'floor'});      // climb: 3.6 up
 s.box(6.4,1.4,46,1.2,2.2,16,'old',{top:'mar'});  // ledge to hang on
 for(const z of[42,46.5,51])bar(s,-1.5,6.0,z,1,0,4);
 s.box(-1,-6,58,8,9.4,6,'sand',{top:'floor'}); s.cyl(-1,66,.45,-4,9,'mar',{p:{climb:true,top:true},prof:[[1.35,0],[1.35,.02],[1.05,.035],[1,.05],[.9,.95],[1.1,.97],[1.3,.985],[1.3,1]]}); s.box(-1,-6,74,8,12,6,'sand',{top:'mos'}); await s.done(); return s; }
const bm=new THREE.MeshStandardMaterial({color:0x6a4a22,metalness:.9,roughness:.42}); export function bar(s,x,y,z,dx,dz,l){ const m=new THREE.Mesh(new THREE.CylinderGeometry(.035,.035,l+.5,10),bm); m.position.set(x+dx*l/2,y,z+dz*l/2); m.rotation.set(dz?Math.PI/2:0,0,dx?Math.PI/2:0); m.castShadow=true; s.g.add(m); return P.addBar(x,y,z,dx,dz,l); }
