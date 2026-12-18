import {createServerSupabase} from "@/lib/supabaseServer";
import {hasSubscriptionAccess} from "@/lib/access";
export const dynamic = "force-dynamic";
export async function GET(request) {
  const supabase = await createServerSupabase();
  const {data:{user}} = await supabase.auth.getUser();
  const headers = {"Cache-Control":"private, no-store","Content-Type":"text/html; charset=utf-8","Content-Security-Policy":"frame-ancestors 'self'"};
  if (!user) return new Response("Sign in to play.",{status:401,headers});
  const {data:profile} = await supabase.from("profiles").select("is_admin, bonus_subscription_until").eq("id",user.id).single();
  if (!profile?.is_admin && !(await hasSubscriptionAccess(supabase,user.id,"premium",profile))) return new Response("Power Pass required.",{status:403,headers});
  return new Response(`<!doctype html><html lang=en><meta charset=utf-8><title>Saltfall | The Broken Kilns</title>
<style>body{margin:0;overflow:hidden;background:#19191b;color:#ffcf93;font:16px system-ui}canvas{width:100vw;height:100vh;outline:0}aside{position:fixed;inset:0;display:grid;place-content:center;text-align:center;letter-spacing:.32em;background:#14191b}progress{width:320px;accent-color:#eeb068}</style>
<canvas id="unity-canvas" tabindex="0"></canvas><aside><h1>SALTFALL</h1><progress max=1></progress><p>THE BROKEN KILNS</p></aside><script src="/saltfall/SaltWeb.loader.js"></script><script>
const base="/saltfall/SaltWeb.";
async function unpack(ext,type){
 const response=await fetch(base+ext+'.bin');
 if(!response.ok)throw Error("Download failed. Reload to retry.");
 const stream=response.body.pipeThrough(new DecompressionStream("gzip"));
 return URL.createObjectURL(new Blob([await new Response(stream).arrayBuffer()],{type}));
}
(async()=>{
 const canvas=document.getElementById("unity-canvas"),bar=document.querySelector("progress");const [dataUrl,codeUrl]=await Promise.all([unpack("data","application/octet-stream"),unpack("wasm","application/wasm")]);
 try{
 await createUnityInstance(canvas,{dataUrl,frameworkUrl:base+"framework.js",codeUrl,companyName:"Tapandscore",productName:"Saltfall",productVersion:"1.0",devicePixelRatio:Math.min(1.35,devicePixelRatio),autoSyncPersistentDataPath:true},n=>bar.value=n);
 document.querySelector("aside").remove();canvas.focus();
 }finally{URL.revokeObjectURL(dataUrl);URL.revokeObjectURL(codeUrl)}
})().catch(e=>{document.querySelector("aside").innerText=String(e)})
</script><!-- MIT License

Copyright(c) 2020 Jordan Peck (jordan.me2@gmail.com)
Copyright(c) 2020 Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE. -->
</html>`,{headers});
}
