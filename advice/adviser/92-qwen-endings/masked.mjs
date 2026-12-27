// Emit masked input only. Read neither guesses nor study 91's result tables.
import { readFileSync } from "node:fs";
import { prepare, panel } from "../91-heads/panel.mjs";
const read = f => readFileSync(new URL("../../../"+f,import.meta.url),"utf8");
const index = prepare(read("transcription/occurrences.tsv"),
                      JSON.parse(read("config/label_doubts.json")));
const cards = panel(index);
const page = c => Number(c.id.split(".")[0]);
const pages = new Set(cards.map(page));
if(index.length!==5277 || cards.length!==83 || pages.size!==41)throw Error("panel");
const family = /^(jed|dies|solch|welch)e[rmns]?$/;
const rows = new Map();
for(const [p,l,k,w] of index){
  if(!pages.has(p))continue;
  const id = p+"."+l;
  if(!rows.has(id)) rows.set(id,[]);
  rows.get(id)[k]=w.replace(family,"$1…");
}
const get = (p,l) => Array.from(rows.get(p+"."+l)??[],w=>w || "?");
const pool = Array.from(rows.keys(),id=>{
  const [p,l]=id.split(".").map(Number);
  return {p,id,t:["|",...get(p,l+1),"|",...get(p,l+2)]};
});
const shape = a => a.map(w=>w==="|" || w==="?" ? w : "w").join("");
const visible = a => a.filter(w=>w!=="|" && w!=="?");
function cost(a,b) {
  const x = shape(a), y = shape(b);
  let d=0;
  for(let i=0;i<Math.max(x.length,y.length);i++) d+=Number(x[i]!==y[i]);
  return 20*Math.abs(x.length-y.length)+10*Math.abs(visible(a).length-visible(b).length)+d;
}
const used=new Set();
let seed=92017;
function choose(c){
  if(!visible(c.next).length) return null;
  const options=[];
  for(const candidate of pool){
    if(candidate.p===page(c))continue;
    const t=candidate.t.slice(0,12-c.same.length);
    if(!visible(t).length || visible(t).join(" ")===visible(c.next).join(" "))continue;
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    options.push({t,id:candidate.id,d:cost(c.next,t),reuse:Number(used.has(candidate.id)),tie:seed});
  }
  options.sort((a,b)=>a.d-b.d || a.reuse-b.reuse || a.tie-b.tie);
  used.add(options[0].id);
  return options[0].t;
}
const out=cards.map(c=>{
  const {root,left,same,next}=c;
  const other=choose(c);
  if([...left,...same,...next,...(other??[])].some(w=>family.test(w)))throw Error("unmasked ending");
  return {root,left,same,next,other};
});
if(out.filter(c=>c.other).length!==63)throw Error("control size");
process.stdout.write(JSON.stringify(out));
