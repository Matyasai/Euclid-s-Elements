import {DagSvg} from "./dag_svg.js";
import {GeometrySvg} from "./geometry_svg.js";

const $=id=>document.getElementById(id);
let graph,selected=null,steps=[],current=0,timer=null;
const dag=new DagSvg($("dag"),selectNode,new Set());
const proof=new GeometrySvg($("proof"),text=>{$("world-coordinate").textContent=text});

async function json(url,options){
  const response=await fetch(url,options);
  const data=await response.json();
  if(!response.ok) throw new Error(data.error||"Request failed.");
  return data;
}
async function load(){
  try{
    graph=await json("/api/graph");
    dag.interactiveIds=new Set(graph.nodes.filter(n=>n.interactive).map(n=>n.id));
    dag.setGraph(graph);
    selectNode("PROP.I.1");
  }catch(error){$("status").textContent=error.message}
}
function showError(message){const box=$("error");box.textContent=message;box.hidden=!message}
function selectNode(id){
  selected=graph.nodes.find(n=>n.id===id);
  if(!selected)return;
  dag.select(id,false);
  $("node-heading").innerHTML=`<h2>${selected.title}</h2><span class="kind-badge">${selected.kind.replaceAll("_"," ")}</span>`;
  $("statement")?.remove();
  const statement=document.createElement("p");statement.id="statement";statement.textContent=selected.statement;$("node-heading").after(statement);
  renderRelationships();
  if(selected.parameters){renderParameters(selected.parameters);loadProof()}else{
    $("parameters").replaceChildren();steps=[];current=0;proof.setProof([],0);renderNarrative();
  }
  $("footer").textContent=`Selected ${selected.id} · ${selected.kind}.`;
}
function renderRelationships(){
  const root=$("relationships");root.replaceChildren();
  for(const [title,ids] of [["Uses",selected.dependencies],["Used by",selected.dependents]]){
    const label=document.createElement("strong");label.textContent=`${title}: `;root.append(label);
    ids.forEach(id=>{const b=document.createElement("button");b.textContent=id;b.className="relationship-link";b.onclick=()=>selectNode(id);root.append(b)});
  }
}
function renderParameters(schema){
  const root=$("parameters");root.replaceChildren();
  const grid=document.createElement("div");grid.className="param-grid";
  schema.fields.forEach(field=>{
    const wrapper=document.createElement("div");wrapper.className="param-field";
    const label=document.createElement("label");label.textContent=field.label;
    const input=document.createElement("input");input.type="number";input.step="any";input.value=field.default;input.dataset.key=field.key;
    wrapper.append(label,input);grid.append(wrapper);
  });
  root.append(grid);
  if(schema.choose_second){
    const check=document.createElement("label");check.innerHTML='<input type="checkbox" data-key="choose_second"> Choose the other intersection';
    root.append(check);
  }
  const apply=document.createElement("button");apply.textContent="Apply";apply.className="primary";apply.onclick=loadProof;root.append(apply);
}
async function loadProof(){
  if(!selected?.parameters)return;
  stop();
  const payload={};
  $("parameters").querySelectorAll("[data-key]").forEach(input=>{
    payload[input.dataset.key]=input.type==="checkbox"?input.checked:Number(input.value);
  });
  try{
    const data=await json(`/api/proof/${selected.id}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    steps=data.steps;current=steps.length?1:0;showError("");proof.setProof(steps,current);renderNarrative();
  }catch(error){steps=[];current=0;showError(error.message);proof.setProof([],0);renderNarrative()}
}
function renderNarrative(){
  const step=steps[current-1];
  $("step-count").textContent=`Step ${current} / ${steps.length}`;
  $("step-description").textContent=step?.description||"";
  $("step-justification").textContent=step?.justification||"";
  $("progress").max=Math.max(steps.length,1);$("progress").value=current;
  $("prev").disabled=current<=1;$("next").disabled=current>=steps.length;$("play").disabled=steps.length<=1;
  $("step-list").replaceChildren();
  steps.forEach((item,index)=>{
    const row=document.createElement("button");row.className=`step-row ${index+1===current?"active":""}`;
    const overview=item.description.length > 72
      ? (()=> {
          const shortened=item.description.slice(0,72);
          const lastSpace=shortened.lastIndexOf(" ");
          return `${shortened.slice(0,lastSpace > 0 ? lastSpace : 72).trimEnd()}…`;
        })()
      : item.description;
    row.innerHTML=`<b>${item.index}</b><span>${overview}</span><small>${item.justification}</small>`;
    row.onclick=()=>jump(index+1);$("step-list").append(row);
  });
}
function jump(index){stop();current=Math.max(1,Math.min(index,steps.length));proof.setProof(steps,current);renderNarrative()}
function stop(){if(timer!==null){clearTimeout(timer);timer=null}$("play").textContent="Play"}
function play(){if(timer!==null){stop();return}if(current>=steps.length)current=0;timer=setTimeout(tick,Number($("speed").value))}
function tick(){if(current<steps.length){current++;proof.setProof(steps,current);renderNarrative();timer=setTimeout(tick,Number($("speed").value))}else stop()}
$("prev").onclick=()=>jump(current-1);$("next").onclick=()=>jump(current+1);$("play").onclick=play;$("reset").onclick=()=>jump(1);
$("fit-proof").onclick=()=>proof.fit();$("grid-toggle").onclick=()=>proof.toggleGrid();
$("dag-fit").onclick=()=>dag.fit();$("edge-mode").onchange=event=>dag.setMode(event.target.value);
$("dag-search").addEventListener("keydown",event=>{if(event.key==="Enter")dag.jump(event.target.value)});
$("dag-jump").onclick=()=>dag.jump($("dag-search").value);
document.addEventListener("keydown",event=>{
  const tag=document.activeElement?.tagName;
  if(tag==="INPUT"||tag==="SELECT"||tag==="TEXTAREA")return;
  if(event.key==="ArrowLeft")jump(current-1);
  else if(event.key==="ArrowRight")jump(current+1);
  else if(event.key===" ") {event.preventDefault();play()}
  else if(event.key.toLowerCase()==="r")jump(1);
  else if(event.key.toLowerCase()==="f")proof.fit();
});
load();
