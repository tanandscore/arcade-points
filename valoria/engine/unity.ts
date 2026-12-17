import * as THREE from "three";

const modes = ["WALK","SPRINT","CLIMB","AIR","SPIRE_DIVE","HIDING"];
const path = "/unity-valoria/Build/ValoriaWeb";

async function startPlayer(canvas: HTMLCanvasElement, progress: (n:number)=>void) {
  const loader = document.createElement("script");
  const urls:string[]=[];
  async function unpack(ext:string,type:string){
    const response=await fetch(path+ext+".bin");
    if(!response.ok || !response.body) throw new Error("Missing Unity file "+ext);
    const stream=response.body.pipeThrough(new DecompressionStream("gzip"));
    return new Response(stream,{headers:{"Content-Type":type}}).blob();
  }
  loader.src = path + ".loader.js";
  try {
    await new Promise<void>((resolve,reject)=>{
      loader.onload=()=>resolve();
      loader.onerror=()=>reject(new Error("Valoria player download failed"));
      document.head.appendChild(loader);
    });
    const files=await Promise.all([unpack(".wasm","application/wasm"),unpack(".data","application/octet-stream")]);
    for(const file of files)urls.push(URL.createObjectURL(file));
    const player = await (window as any).createUnityInstance(canvas,{
      dataUrl:urls[1], frameworkUrl:path+".framework.js", codeUrl:urls[0],
      companyName:"Tap and Score", productName:"Shadow of Valoria", productVersion:"1.0",
      devicePixelRatio:1, streamingAssetsUrl:"/unity-valoria/StreamingAssets",
    },progress);
    return player;
  } finally { urls.forEach(url=>URL.revokeObjectURL(url)); loader.remove(); }
}

export async function openValoria(game:any,progress:(n:number)=>void) {
  const canvas=document.createElement("canvas");
  canvas.id="valoria-unity-canvas";
  canvas.style.cssText="position:absolute;inset:0;width:100%;height:100%;pointer-events:none";
  canvas.setAttribute("aria-hidden","true");
  game.mount.prepend(canvas);
  const player=await startPlayer(canvas,progress).catch(error=>{canvas.remove();throw error;});
  const module=player.Module;
  const deadline=performance.now()+20000;
  while(!module.valoriaData && !game.dead && performance.now()<deadline)
    await new Promise(resolve=>setTimeout(resolve,50));
  if(game.dead || !module.valoriaData) {
    await player.Quit();
    canvas.remove();
    throw new Error("Unity player did not initialise");
  }
  return {
    bind() {
      const pk=game.pk;
      const original=pk.step.bind(pk);
      pk.step=(dt:number,input:any,angle:number,boxes:any[])=>{
        const mem:Float32Array=module.valoriaData();
        if(boxes.length>4095)return original(dt,input,angle,boxes,[]);
        mem.set([pk.pos.x,pk.pos.y,pk.pos.z,pk.vel.x,pk.vel.y,pk.vel.z,pk.yaw,
          modes.indexOf(pk.state),dt,input.fwd,input.right,+input.sprint,+input.jump,
          +input.drop,+input.crouch,input.lockYaw??NaN,angle,pk.diveTarget?.x??NaN,
          pk.diveTarget?.z??NaN,boxes.length]);
        let offset=24;
        for(const b of boxes) {
          mem[offset++]=b.min.x; mem[offset++]=b.min.y; mem[offset++]=b.min.z;
          mem[offset++]=b.max.x; mem[offset++]=b.max.y; mem[offset++]=b.max.z;
          mem[offset++]=b.isHaystack?1:0; mem[offset++]=b.isSyncPerch?1:0;
        }
        player.SendMessage("Valoria","Step");
        const out=module.valoriaData();
        pk.pos.set(out[0],out[1],out[2]);
        pk.vel.set(out[3],out[4],out[5]);
        pk.yaw=out[6]; pk.state=modes[out[7]];
        return {hay:boxes[out[20]]??null,hardFallDamage:out[21],startedDive:!!out[22],spireDiveLanded:out[20]>=0};
      };
      const classicCamera=game.placeCamera.bind(game);
      if(module.valoriaFollow)game.placeCamera=(dt:number)=>{
        const p=game.P, v=game.vp, cam=game.camera;
        const lock=p.lock&&!p.lock.dead?p.lock:null;
        const buf:Float32Array=module.valoriaData();
        buf.set([p.x,p.y,p.z,dt,game.camYaw,game.camPitch,+!!p.crouch,
          +(p.mode==="climb"),+!!p.sprint,cam.fov,game.camD??0,lock?.x??NaN,
          lock?.z??NaN,+!!game.sense,v?v.t/v.dur:-1,v?.a0??0,v?.x??0,v?.y??0,0,v?.z??0]);
        let count=0;
        game.col.near(p.x,p.z,7.5,(s:any)=>{
          if(s.tag==="wall"||count>=4096)return;
          if(count<4095){
            const i=24+8*count;
            buf[i]=s.x0;buf[i+1]=s.y0||0;buf[i+2]=s.z0;
            buf[i+3]=s.x1;buf[i+4]=s.y1;buf[i+5]=s.z1;
          }
          count++;
        });
        if(count>4095)return classicCamera(dt);
        buf[18]=count;
        player.SendMessage("Valoria","Follow");
        const out=module.valoriaData();
        if(!Number.isFinite(out[8])||out[8]<50||out[8]>80)return classicCamera(dt);
        game.camYaw=out[6];game.camD=out[7];cam.fov=out[8];
        const shake=v?0:(game.shakeA||0)*.12;
        cam.position.set(out[0]+(Math.random()-.5)*shake,out[1]+(Math.random()-.5)*shake,out[2]+(Math.random()-.5)*shake);
        cam.lookAt(out[3],out[4],out[5]);
        const state=game.scene.userData.cam??={x:0,z:0};
        state.x=cam.position.x;state.z=cam.position.z;
        cam.updateProjectionMatrix();
      };
      game.W.sky.visible=false;
      game.scene.background=null;
      game.renderer.setClearColor(0,0);
      game.scene.fog=new THREE.FogExp2(0x775467,.0068);
      game.hemi.color.set(0xb2beff);
      game.hemi.groundColor.set(0x704343);
      game.sun.color.set(0xffb073);
      game.sun.position.set(-55,34,83);
      game.renderer.toneMappingExposure=1.16;
      const water=game.W.sea.material;
      water.fragmentShader=`
        uniform float t;
        varying vec3 vp;
        varying float h;
        void main(){
          vec2 p=vp.xz;
          float a=sin(p.x*2.7+p.y*.63+t*1.7);
          float b=sin(p.y*3.8-p.x*.77+t*2.3);
          float c=sin(p.x*6.9+p.y*4.1-t*2.1);
          vec3 eye=normalize(cameraPosition-vp);
          vec3 n=normalize(vec3(.049*a+.028*c,1.,.087*b+.055*h));
          vec3 reflected=reflect(-eye,n);
          float edge=pow(1.-max(0.,dot(eye,n)),3.);
          float light=max(0.,dot(reflected,normalize(vec3(-.55,.088,.83))));
          vec3 col=mix(vec3(.009,.063,.088),vec3(.168,.109,.19),edge);
          col+=vec3(1.,.37,.12)*(.36*pow(light,18.)+2.2*pow(light,310.));
          col+=vec3(.05,.11,.16)*(.45+.55*h)*smoothstep(.58,1.,a*b);
          gl_FragColor=vec4(mix(col,vec3(.18,.091,.13),smoothstep(95.,380.,distance(cameraPosition,vp))),1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`;
      water.needsUpdate=true;
      const flare=document.createElement("canvas");
      flare.width=flare.height=96;
      const brush=flare.getContext("2d")!;
      const blend=brush.createRadialGradient(48,48,0,48,48,48);
      blend.addColorStop(0,"rgba(255,248,197,.9)");
      blend.addColorStop(.09,"rgba(255,174,68,.43)");
      blend.addColorStop(.32,"rgba(255,116,34,.14)");
      blend.addColorStop(1,"rgba(255,74,20,0)");
      brush.fillStyle=blend;
      brush.fillRect(0,0,96,96);
      const lens=new THREE.CanvasTexture(flare);
      lens.colorSpace=THREE.SRGBColorSpace;
      const halos=game.lampLights.map((lamp:THREE.PointLight)=>{
        const halo=new THREE.Sprite(new THREE.SpriteMaterial({
          map:lens,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false
        }));
        halo.scale.setScalar(3.4);
        lamp.add(halo);
        return halo;
      });
      const key=new THREE.Vector3(-55,34,83);
      const anchor=new THREE.Vector3();
      const cameraRight=new THREE.Vector3().crossVectors(key,new THREE.Vector3(0,1,0)).normalize();
      const cameraUp=new THREE.Vector3().crossVectors(cameraRight,key).normalize();
      const texel=96/2048;
      function updateLight() {
        const focus=game.mode==="menu"?game.camera.position:game.rig.position;
        anchor.copy(focus);
        for(const axis of [cameraRight,cameraUp]) {
          const along=anchor.dot(axis);
          anchor.addScaledVector(axis,Math.round(along/texel)*texel-along);
        }
        game.sun.target.position.copy(anchor);
        game.sun.position.copy(anchor).add(key);
        halos.forEach((halo:THREE.Sprite,i:number)=>{
          halo.material.opacity=Math.min(.87,game.lampLights[i].intensity*.2);
        });
      }
      module.valoriaTick=(now:number)=>{
        if(game.dead)return;
        updateLight();
        game.loop(now);
        const mem=module.valoriaData();
        const matrix=game.camera.matrixWorld.elements;
        mem[23]=game.camera.fov;
        mem.set([-matrix[8],-matrix[9],-matrix[10],matrix[4],matrix[5],matrix[6]],mem.length-6);
      };
    },
    close() {
      module.valoriaTick=null;
      canvas.remove();
      void player.Quit();
    }
  };
}

