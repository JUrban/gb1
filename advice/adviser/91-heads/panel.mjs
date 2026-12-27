function prepare(tsv,doubts) {
  const skip = new Set([25,45,64,68,85,91,113]);
  const flagged = new Set(doubts.words.map(({page,line,k})=>[page,line,k].join(".")));
  const out=[];
  const [header,...lines] = tsv.trimEnd().split(/\r?\n/);
  if(!header.startsWith("crop\tpage\tline\tword\twritten\tnorm\t")) throw new Error("header");
  for (const raw of lines) {
    const row=raw.split("\t");
    if (row.length!==10) throw new Error("columns");
    const [page,line,k]=row.slice(1,4).map(Number);
    if(skip.has(page)||row[8]!=="hand"||flagged.has([page,line,k].join(".")))continue;
    out.push([page,line,k,row[5]]);
  }
  return out.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]);
}

// Input of [page, line, slot, norm] from study 91's hand index, already filtered.
function panel(input) {
  const demo = new Set([1, 12, 35, 100, 120]);
  const family = /^(jed|dies|solch|welch)e([rmns]?)$/;
  const lines = new Map(), cards = [];
  for (const [page,line,k,w] of input) {
    if (demo.has(page)) continue;
    const key = page+"."+line;
    if (!lines.has(key)) lines.set(key,[]);
    const row=lines.get(key);
    if(row[k]!==undefined) throw new Error("Duplicate "+key+"."+k);
    row[k]=w;
  }
  function tokens(row) {return Array.from(row??[],w=>w ? w.replace(family,"$1…") : "?");}
  for (const [key,row] of lines) {
    const [page,line]=key.split(".").map(Number);
    const get=i=>tokens(lines.get(page+"."+(line+i)));
    row.forEach((w,k)=>{
      const match=w.match(family);
      if(!match) return;
      const left = get(-1).concat("|", get(0).slice(0,k)).slice(-10);
      let same = get(0).slice(k+1, k+11);
      let next = ["|",...get(1),"|",...get(2)].slice(0,12-same.length);
      cards.push({id:key+"."+k,root:match[1],truth:w,left,same,next});
    });
  }
  let seed=9107;
  for(let n=cards.length;n>1;n--){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const j=seed%n;
    [cards[n-1],cards[j]]=[cards[j],cards[n-1]];
  }
  return cards;
}

export { prepare, panel };
