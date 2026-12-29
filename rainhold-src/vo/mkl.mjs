import fs from 'fs'; import {CON} from '/tmp/acts.mjs'; import {CUT} from '/tmp/cut.mjs';
const s=JSON.parse(fs.readFileSync('../web/public/story.json')),L=[],S=new Set(); const add=(w,t)=>{const k=w+'|'+t;if(!S.has(k)){S.add(k);L.push([w,t]);}};
for(const k in s.s){const c=CUT[k];(c?c.map(i=>s.s[k][i]):s.s[k]).forEach(([w,t])=>add(w,t));} for(const w in s.b)s.b[w].forEach(t=>add(w,t)); const n=L.length; for(const c of CON)for(const[w,t]of c.b||[])add(w,t); fs.writeFileSync('lines.json',JSON.stringify(L)); console.log(n,L.length);
