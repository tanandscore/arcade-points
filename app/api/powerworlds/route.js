import {createServerSupabase} from "@/lib/supabaseServer";
import {hasSubscriptionAccess} from "@/lib/access";
export const dynamic = "force-dynamic";
export async function GET(request) {
  const slug = new URL(request.url).searchParams.get("game");
  if (!["emberwatch","tidebound"].includes(slug)) return new Response(null,{status:404});
  const supabase = await createServerSupabase();
  const {data:{user}} = await supabase.auth.getUser();
  const headers = {"Cache-Control":"private, no-store","Content-Type":"text/html; charset=utf-8","Content-Security-Policy":"frame-ancestors 'self'"};
  if (!user) return new Response("Sign in to play.",{status:401,headers});
  const {data:profile} = await supabase.from("profiles").select("is_admin, bonus_subscription_until").eq("id",user.id).single();
  if (!profile?.is_admin && !(await hasSubscriptionAccess(supabase,user.id,"premium",profile))) return new Response("Power Pass required.",{status:403,headers});
  return new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Power Worlds</title>
<style>*{box-sizing:border-box}body{margin:0;background:#101629;color:white;font:600 18px system-ui;overflow:hidden}canvas{display:block;width:100vw;height:100dvh;outline:none}main{position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(ellipse at center,#253852,#090e1a)}h1{letter-spacing:.14em}progress{width:100%;accent-color:#47fbdc}small{margin-top:20px;color:#bad5ea}</style>
<canvas id="powerworld" tabindex="0"></canvas><main><h1></h1><progress max="1"></progress><small></small></main>
<script src="/powerworlds/Build/PowerWeb.loader.js"></script><script>
const sea=new URLSearchParams(location.search).get("game")==="tidebound", canvas=document.querySelector('canvas'),bar=document.querySelector('progress'),info=document.querySelector('small');
document.title=document.querySelector('h1').textContent=sea?'TIDEBOUND':'EMBERWATCH';
info.textContent=sea?'Charting island routes…':'Lighting the valley…';
const base='/powerworlds/Build/PowerWeb.';
async function unpack(ext,type){
 const response=await fetch(base+ext+'.bin');
 if(!response.ok)throw Error("Download failed. Reload to retry.");
 const stream=response.body.pipeThrough(new DecompressionStream("gzip"));
 return URL.createObjectURL(new Blob([await new Response(stream).arrayBuffer()],{type}));
}
(async()=>{
 const [dataUrl,codeUrl]=await Promise.all([unpack("data","application/octet-stream"),unpack("wasm","application/wasm")]);
 try{
 await createUnityInstance(canvas,{dataUrl,frameworkUrl:base+"framework.js",codeUrl,companyName:"Tap and Score",productName:"Power Worlds",productVersion:"1.0",devicePixelRatio:Math.min(1.35,devicePixelRatio),autoSyncPersistentDataPath:true},n=>bar.value=n);
 document.querySelector("main").remove();canvas.focus();
 }finally{URL.revokeObjectURL(dataUrl);URL.revokeObjectURL(codeUrl)}
})().catch(e=>{info.textContent=String(e);bar.remove()})
</script></html>`,{headers});
}
