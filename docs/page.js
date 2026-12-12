"use strict";
const el = id => document.getElementById(id);

// A parametric trefoil. Draw the wire mesh back to front on the paper.
function drawSurface() {
  const canvas = el("surface"), c = canvas.getContext("2d");
  const { sin, cos, PI, hypot } = Math;
  c.scale(2,2);
  const norm = v => v.map(x=>x/hypot(...v));
  const cross = ([a,b,c],[x,y,z]) => [b*z-c*y,c*x-a*z,a*y-b*x];
  const center = t => [sin(t)+2*sin(2*t),cos(t)-2*cos(2*t),-1.13*sin(3*t)];
  function point(t,u) {
    const p=center(t), q=center(t+.0001);
    const v=norm(q.map((x,i)=>x-p[i])), n=norm(cross(v,[0,0,1])), b=cross(v,n);
    const w=.51+.12*cos(3*t);
    const [x,y,z]=p.map((x,i)=>x+w*(cos(u)*n[i]+sin(u)*b[i]));
    const a=-.45, h=.61, f=x*cos(a)-y*sin(a),g=x*sin(a)+y*cos(a);
    return [f, g*cos(h)+z*sin(h), z*cos(h)-g*sin(h)];
  }
  const cells=[], N=156, M=32;
  const ring = Array.from({length:N}, (_,i) =>
    Array.from({length:M}, (_,j) => point(2*PI*i/N,2*PI*j/M)));
  const coords=ring.flat();
  const bounds=i=>[Math.min(...coords.map(p=>p[i])),Math.max(...coords.map(p=>p[i]))];
  const [x0,x1]=bounds(0), [y0,y1]=bounds(1);
  for(let i=0;i<N;i++) for(let j=0;j<M;j++){
    const k=(i+1)%N,l=(j+1)%M;
    const poly=[ring[i][j],ring[k][j],ring[k][l],ring[i][l]];
    cells.push({poly,z:poly.reduce((s,p)=>s+p[2],0)/4,j,i});
  }
  const map=([x,y])=>[47+565*(x-x0)/(x1-x0),32+383*(y-y0)/(y1-y0)];
  for (const {poly,z,j} of cells.sort((a,b)=>a.z-b.z)) {
    const xy=poly.map(map);
    c.beginPath();
    xy.forEach(([x,y])=>c.lineTo(x,y)); c.closePath();
    const shade=Math.round(88+7*Math.sin(j*2*PI/M)+z);
    c.fillStyle="hsl(164 22% "+shade+"%)";
    c.fill();
    c.lineWidth=.76;
    c.strokeStyle="#256358";
    c.stroke();
    if (j===4||j===20) {
      c.beginPath();c.moveTo(...xy[0]);c.lineTo(...xy[1]);
      c.lineWidth=2.6;c.strokeStyle="#cc792f";c.stroke();
    }
  }
}
drawSurface();

// Downloads from file:// pages need a blob URL in some browsers.
if (location.protocol === "file:") {
  const pairs = examples.map(({id,formal,informal,source_row}) => {
    const fields = Object.entries({id,formal,informal,source_row});
    return "{" + fields.map(([k,v]) => JSON.stringify(k)+": "+JSON.stringify(v)).join(", ") + "}\n";
  });
  el("testDownload").href = URL.createObjectURL(
    new Blob(pairs,{type:"application/x-ndjson;charset=utf-8"}));
}

const picks = new Map([
  [28,"Cubic functions"],[12,"Divisibility"],[69,"Quadratic inequalities"],
  [172,"The floor function"],[13,"A function at zero"],[165,"A false inequality"],
  [118,"Choosing signs"],[102,"An even integer"],[143,"A harmonic sum"]
]);
const all = [...Array.from(picks.keys(),row=>examples.find(e=>e.row===row)),
             ...examples.filter(e=>!picks.has(e.row))];
const picker=el("picker"), filter=el("filter");
const labels={original:"Original statement proved",notation:"Proved after notation repair",
  revised:"Revised statement proved",open:"Type checked · unproved",counterexample:"Claim refuted over ℝ"};
const alerts={domain_symbols:"Number domains differ",logical_symbols:"Logical symbols differ",
  empty:"No answer recovered",proof_hole:"Unfinished proof",trailing_text:"Trailing text",
  missing_body:"No assigned proof body"};
const filters=[
  ["all","All problems",()=>true],
  ["proved","Proved",r=>!!r.proof],
  ["revised","Revised and proved",r=>r.status==="revised"],
  ["counter","Counterexamples",r=>!!r.counter],
  ["open","Unproved",r=>r.status==="open"],
  ["errors","Archive errors",r=>!!r.error],
  ["domain","Domain flags",r=>r.flags.includes("domain_symbols")]
];
for(const [value,label,match] of filters){
  filter.add(new Option(label+" ("+all.filter(e=>match(reviews[e.id])).length+")",value));
}
let list=all, idx=0, reverse=false;
function selectRows(row) {
  const match=filters.find(([value])=>value===filter.value)[2];
  list=all.filter(e=>match(reviews[e.id]));
  picker.replaceChildren();
  for(const e of list){
    picker.add(new Option("Row "+e.row+" · "+(picks.get(e.row)||"Lean-Workbook "+e.id.split("_").pop()),e.row));
  }
  idx=Math.max(0,list.findIndex(e=>e.row===row));
}
function display(id, text, lean){
  el(id).classList.toggle("code",lean);
  el(id).textContent=text;
}
function render(reset=true){
  const e=list[idx], r=reviews[e.id];
  picker.selectedIndex=idx;
  el("count").textContent=(idx+1)+" / "+list.length;
  el("from").textContent=reverse?"Mathematical English":"Lean 4 · statement";
  el("to").textContent=reverse?"Lean 4 · statement":"Mathematical English";
  el("f2i").setAttribute("aria-pressed",String(!reverse));
  el("i2f").setAttribute("aria-pressed",String(reverse));
  display("source",reverse?e.informal:e.formal,!reverse);
  display("prediction",reverse?e.formal:e.informal,reverse);
  el("status").textContent=labels[r.status];
  el("status").className="badge "+r.status;
  el("identity").textContent="Row "+e.row+" · "+e.id;
  el("identity").href="#row-"+e.row;
  el("review").hidden=!r.note;
  el("review").textContent=r.note||"";
  el("proof").hidden=!r.proof;
  el("proofCode").textContent=r.proof||"";
  el("counter").hidden=!r.counter;
  el("counterCode").textContent=r.counter||"";
  el("counterLabel").textContent=e.row===28?"Counterexample over ℂ":"Counterexample over ℝ";
  el("target").textContent=reverse?e.oldEnglish:e.oldLean;
  el("verbatim").textContent=(reverse?e.i2f:e.f2i)||"No answer recovered.";
  el("flags").textContent=reverse ? r.flags.map(f=>alerts[f]).join(" · ") : "";
  el("diagnostic").textContent=r.error?"Original Lean diagnostic — "+r.error:"";
  if(reset){
    el("proof").open=!!r.proof;
    el("counter").open=!r.proof;
    el("raw").open=false;
  }
}
function move(index){
  idx=(index+list.length)%list.length;
  render();
  history.replaceState(null,"","#row-"+list[idx].row);
}
function deepLink(){
  const match=location.hash.match(/^#row-(\d+)$/);
  if(!match || !examples.some(e=>e.row===Number(match[1])))return;
  filter.value="all";selectRows(Number(match[1]));render();
  el("explore").scrollIntoView({behavior:"instant"});
}
picker.onchange=()=>move(picker.selectedIndex);
filter.onchange=()=>{selectRows(list[idx].row);move(idx)};
el("prev").onclick=()=>move(idx-1);
el("next").onclick=()=>move(idx+1);
el("f2i").onclick=()=>{reverse=false;render(false)};
el("i2f").onclick=()=>{reverse=true;render(false)};
el("identity").onclick=()=>{history.replaceState(null,"","#row-"+list[idx].row);return false};
selectRows(28);render();deepLink();
window.addEventListener("hashchange",deepLink);


function plot(clean){
  el("stored").setAttribute("aria-pressed",String(!clean));
  el("rescored").setAttribute("aria-pressed",String(clean));
  el("description").textContent=clean?
    "Diagnostic rescore of the same 200 saved rows, with FIRMA’s input prompts removed. No models were rerun.":
    "Overall scores from Table 3 of the paper, reproduced from the 200 archived rows.";
  el("plot").replaceChildren();
  for(const [name,score] of [["FIRMA",clean ? .476 : .304],["BFS-Prover-V1-7B",.081],["REAL-Prover",.005]]){
    const card=document.createElement("div");
    const label=document.createElement("small"), b=document.createElement("b"),bar=document.createElement("i"),fill=document.createElement("span");
    label.textContent=name;b.textContent=score.toFixed(3);
    fill.style.width=score*100+"%";bar.append(fill);card.append(label,b,bar);el("plot").append(card);
  }
}
el("stored").onclick=()=>plot(false);
el("rescored").onclick=()=>plot(true);
plot(false);

el("citecopy").onclick=async function(){
  const label=this.querySelector("span");
  try {
    await navigator.clipboard.writeText(el("bib").textContent);
    label.textContent="Copied";
  } catch {
    const sel=window.getSelection(),range=document.createRange();
    range.selectNodeContents(el("bib"));sel.removeAllRanges();sel.addRange(range);
    label.textContent="Selected for copying";
  }
  setTimeout(()=>label.textContent="Copy BibTeX",2200);
};
