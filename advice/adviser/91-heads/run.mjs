import { readFileSync } from "node:fs";
import { prepare, panel } from "./panel.mjs";

function score(cards, guesses) {
  const keys = ["left","row","ahead"];
  if (cards.length!==83 || keys.some(k=>guesses[k].length!==cards.length)) throw new Error("panel size");
  const endings=["e","er","es","en","em"];
  const rows=cards.map(({id,root,truth,same,next},i)=>{
    const page=id.split(".")[0];
    const other=cards.filter(x=>x.root===root && x.id.split(".")[0]!==page);
    const count=x=>other.filter(r=>r.truth===root+x).length;
    const mode=root+endings.reduce((a,b)=>count(b)>count(a)?b:a);
    const choice=Object.fromEntries(keys.map(k=>[k,guesses[k][i]]));
    for (const w of Object.values(choice)) if (!endings.some(s=>root+s===w)) throw new Error("bad choice");
    return {i:i+1,id,page,root,truth,mode,...choice,more:next.some(x=>x!=="?"&&x!=="|"),first:same[0]??"|"};
  });
  const stats=a=>{
    const ids=test=>a.filter(test).map(r=>r.i);
    const correct=k=>ids(r=>r[k]===r.truth).length;
    const changes=(b,c)=>({
      gains:ids(r=>r[b]!==r.truth&&r[c]===r.truth),
      losses:ids(r=>r[b]===r.truth&&r[c]!==r.truth),
      other:ids(r=>r[b]!==r.truth&&r[c]!==r.truth&&r[b]!==r[c])
    });
    const pages=[...new Set(a.map(r=>r.page))];
    const net=pages.map(p=>a.filter(r=>r.page===p).reduce((s,r)=>s+Number(r.row===r.truth)-Number(r.left===r.truth),0));
    return {
      n:a.length,pages:pages.length,
      correct:Object.fromEntries(["mode",...keys].map(k=>[k,correct(k)])),
      rowVsLeft:changes("left","row"),aheadVsRow:changes("row","ahead"),
      gainsToMode:ids(r=>r.left!==r.truth&&r.row===r.truth&&r.mode===r.truth).length,
      pageWins:net.filter(x=>x>0).length,pageLosses:net.filter(x=>x<0).length
    };
  };
  const firstPage=rows.filter((r,i)=>rows.findIndex(x=>x.page===r.page)===i);
  const isolated=rows.filter(r=>rows.filter(x=>x.page===r.page).length===1);
  return {all:stats(rows),firstPage:stats(firstPage),isolated:stats(isolated),byRoot:Object.fromEntries(["jed","dies","solch","welch"].map(k=>[k,stats(rows.filter(r=>r.root===k))])),
    more:stats(rows.filter(r=>r.more)),edge:stats(rows.filter(r=>r.first==="|")),rows};
}

function run(mode, read) {
  const data = prepare(read("../../../transcription/occurrences.tsv"),
    JSON.parse(read("../../../config/label_doubts.json")));
  const cards = panel(data);
  const keys = ["left","row","ahead"];
  if (keys.includes(mode)) {
    return cards.map(({root,left,same,next},i) => [
      i+1, ...left, root+"_",
      ...(mode==="left" ? [] : same),
      ...(mode==="ahead" ? next : [])
    ].join(" ")).join("\n")+"\n";
  }
  if (mode!=="score" && mode!=="rows") throw new Error("use left, row, ahead, score or rows");
  const guesses = Object.fromEntries(keys.map(k=>[k,read(k+".txt").trim().split(/\s+/)]));
  const {rows,...totals} = score(cards, guesses);
  if (mode==="score") return JSON.stringify(totals,null,2)+"\n";
  const fields=["i","id","root","truth","mode",...keys,"more"];
  return [fields.join("\t"), ...rows.map(r=>fields.map(k=>r[k]).join("\t"))].join("\n")+"\n";
}

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
process.stdout.write(run(process.argv[2] ?? "score", read));
