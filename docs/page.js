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
  document.querySelector("a[download]").href = URL.createObjectURL(
    new Blob(pairs,{type:"application/x-ndjson;charset=utf-8"}));
}

const notes = [
  [28,"Cubic functions",
   "The English keeps the implication and both cubic expressions. The real-number domain is left implicit.",
   "The model chose ℂ instead of ℝ. Over the complex numbers, 0 and i both map to 0 under x³ + x, so the claim fails."],
  [12,"Divisibility",
   "The symbol ↔ requires both directions. The English states only the forward implication.",
   "The generated statement keeps the integer domain, conjunction and equivalence. Its proof is still missing."],
  [69,"Quadratic inequalities",
   "The conclusion is wrong. A real value such as x = 0 satisfies the inequality.",
   "The statement preserves the real domain and strict inequality. The theorem name differs from the reference."],
  [172,"The floor function",
   "The floor is the greatest integer at most the input. Since −√17 lies between −5 and −4, the result is −5.",
   "The answer changes −5 to −10. Compare the reference to see the mathematical difference."],
  [13,"A function at zero",
   "The translation preserves the hypothesis and both possible values of the function at zero.",
   "The output treats f as an integer. The reference needs a function from natural numbers to natural numbers."]
];
const picks = new Map(notes.map(x=>[x[0],x]));
const ordered = [...notes.map(n=>examples.find(e=>e.row===n[0])), ...examples.filter(e=>!picks.has(e.row))];
const picker=el("picker");
ordered.forEach((e,i)=>picker.add(new Option(picks.get(e.row)?.[1] || "Lean-Workbook · "+e.id.split("_").pop(),i)));
let idx=0,reverse=false;
function show(id, text, lean) {
  const field = el(id);
  field.classList.toggle("code",lean);
  if (lean) text=text.replace(/^(theorem \S+) /,"$1\n  ").replace(/\s+:=\s+by sorry$/, " := by sorry");
  else if (picks.has(ordered[idx].row)) {
    text=text.replaceAll("$","").replaceAll("_1","₁").replaceAll("_2","₂").replaceAll("^3","³").replaceAll("^2","²")
      .replaceAll("\\sqrt{17}","√17").replaceAll("\\sqrt","√").replaceAll("\\lfloor","⌊").replaceAll("\\rfloor","⌋")
      .replaceAll("\\mathbb{R}","ℝ").replaceAll("\\in","∈").replaceAll("\\{","{").replaceAll("\\}","}")
      .replaceAll("\\ge","≥").replaceAll("\\le","≤").replaceAll("\\Leftrightarrow"," ⇔ ")
      .replaceAll("\\begin{cases}8|n \\ 5|n \\end{cases}","8 ∣ n and 5 ∣ n").replaceAll("40|n","40 ∣ n").replaceAll("\\ "," ");
  }
  field.textContent=text.trim()||"No recoverable answer.";
}
function render(){
  const e=ordered[idx],note=picks.get(e.row);
  picker.selectedIndex=idx;
  el("count").textContent=(idx+1)+" / "+ordered.length;
  el("from").textContent=reverse?"English · input":"Lean 4 · input";
  el("to").textContent=reverse?"Lean 4 · FIRMA output":"English · FIRMA output";
  el("f2i").setAttribute("aria-pressed",String(!reverse));
  el("i2f").setAttribute("aria-pressed",String(reverse));
  show("source",reverse?e.informal:e.formal,!reverse);
  show("prediction",reverse?e.i2f:e.f2i,reverse);
  const flag = {lean_workbook_plus_43618:"The source theorem is missing a declaration colon. This original reference is preserved for score replay.",lean_workbook_plus_62586:"The source includes a stray @above marker. This original reference is preserved for score replay."}[e.id];
  el("review").hidden=!note && !flag;
  if(flag) el("review").textContent=flag;
  if(note){
    const title=document.createElement("strong");
    title.textContent="What to notice";
    el("review").replaceChildren(title,document.createTextNode(note[reverse?3:2]));
  }
  el("target").textContent=reverse?e.formal:e.informal;
  el("verbatim").textContent=(reverse?e.i2f:e.f2i)||"No recoverable answer.";
  el("row").textContent="Comparison row "+e.row+" · "+e.id;
}
picker.onchange=()=>{idx=picker.selectedIndex;render()};
el("prev").onclick=()=>{idx=(idx+ordered.length-1)%ordered.length;render()};
el("next").onclick=()=>{idx=(idx+1)%ordered.length;render()};
el("f2i").onclick=()=>{reverse=false;render()};
el("i2f").onclick=()=>{reverse=true;render()};
render();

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
