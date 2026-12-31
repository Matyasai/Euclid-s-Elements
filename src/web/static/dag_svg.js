const NS="http://www.w3.org/2000/svg";
const nodeColors={definition:"#e8eafe",postulate:"#e2f3ec",common_notion:"#fff1d6",proposition:"#fce7ef"};
const el=(name,a={})=>{const n=document.createElementNS(NS,name);Object.entries(a).forEach(([k,v])=>n.setAttribute(k,v));return n};

export class DagSvg {
  constructor(svg,onSelect,interactiveIds) {
    this.svg=svg; this.onSelect=onSelect; this.interactiveIds=interactiveIds;
    this.graph=null; this.selected=null; this.mode="Direct"; this.zoom=1;
    this.pan=null;
    this.view=null;
    this.contentBounds=null;
    svg.addEventListener("click",event=>{
      const card=event.target.closest("[data-node]");
      if(card) this.select(card.dataset.node);
    });
    svg.addEventListener("pointerdown",event=>{
      if(!event.target.closest("[data-node]")) {
        this.pan={x:event.clientX,y:event.clientY};
        svg.setPointerCapture(event.pointerId);
      }
    });
    svg.addEventListener("pointermove",event=>{
      if(!this.pan)return;
      const dx=event.clientX-this.pan.x,dy=event.clientY-this.pan.y;
      this.pan={x:event.clientX,y:event.clientY};
      if(!this.view)return;
      const rect=svg.getBoundingClientRect();
      this.view.x -= dx * this.view.w / rect.width;
      this.view.y -= dy * this.view.h / rect.height;
      this._applyView();
    });
    svg.addEventListener("pointerup",()=>{this.pan=null});
    svg.addEventListener("wheel",event=>{
      event.preventDefault();
      if(!this.view)return;
      const rect=svg.getBoundingClientRect();
      const cursorX=this.view.x+(event.clientX-rect.left)*this.view.w/rect.width;
      const cursorY=this.view.y+(event.clientY-rect.top)*this.view.h/rect.height;
      const factor=event.deltaY<0?1.12:1/1.12;
      const nextW=this.view.w/factor,nextH=this.view.h/factor;
      this.view.x=cursorX-(cursorX-this.view.x)*nextW/this.view.w;
      this.view.y=cursorY-(cursorY-this.view.y)*nextH/this.view.h;
      this.view.w=nextW;
      this.view.h=nextH;
      this.zoom*=factor;
      this._applyView();
    },{passive:false});
  }
  setGraph(graph){this.graph=graph;this.view=null;this.draw();this.fit()}
  setMode(mode){this.mode=mode;this.draw()}
  select(id,notify=true){this.selected=id;this.draw();if(notify)this.onSelect(id)}
  fit(){
    if(!this.contentBounds)return;
    const rect=this.svg.getBoundingClientRect();
    const padding=24;
    const bounds=this.contentBounds;
  const width=bounds.maxX-bounds.minX+padding*2;
  const height=bounds.maxY-bounds.minY+padding*2;
    const scale=Math.min(rect.width/width,rect.height/height);
  const viewW=rect.width/scale,viewH=rect.height/scale;
    this.view={
    x:bounds.minX-padding-(viewW-width)/2,
    y:bounds.minY-padding-(viewH-height)/2,
    w:viewW,
    h:viewH,
    };
    this.zoom=1;
    this._applyView();
  }
  _applyView(){
    if(!this.view)return;
    this.svg.setAttribute("viewBox",
      `${this.view.x} ${this.view.y} ${this.view.w} ${this.view.h}`);
  }
  jump(query){
    const q=query.trim().toLowerCase();
    const node=this.graph.nodes.find(n=>n.id.toLowerCase().includes(q)||n.title.toLowerCase().includes(q));
    if(node)this.select(node.id);
  }
  ancestry(id){
    const out=new Set([id]),pending=[id];
    while(pending.length){const current=pending.pop();const node=this.graph.nodes.find(n=>n.id===current);
      node.dependencies.forEach(dep=>{if(!out.has(dep)){out.add(dep);pending.push(dep)}})}
    return out;
  }
  draw(){
    if(!this.graph)return;
    const width=this.svg.clientWidth||700,height=this.svg.clientHeight||500;
    this.svg.replaceChildren();
    const cardW=210,cardH=68,gapX=80,gapY=20,pad=24;
    const positions=new Map(),levels=new Map();
    const tallest=Math.max(...this.graph.layers.map(l=>l.length*cardH+(l.length-1)*gapY),0);
    this.graph.layers.forEach((layer,level)=>{
      const columnHeight=layer.length*cardH+(layer.length-1)*gapY;
      const top=pad+(tallest-columnHeight)/2;
      layer.forEach((id,row)=>{
        positions.set(id,{x:pad+level*(cardW+gapX),y:top+row*(cardH+gapY)});
        levels.set(id,level);
      });
    });
    this.contentBounds={
      minX:Math.min(...[...positions.values()].map(p=>p.x)),
      minY:Math.min(...[...positions.values()].map(p=>p.y)),
      maxX:Math.max(...[...positions.values()].map(p=>p.x+cardW)),
      maxY:Math.max(...[...positions.values()].map(p=>p.y+cardH)),
    };
    if(!this.view){
      this.view={x:0,y:0,w:width,h:height};
    }
    this._applyView();
    const active=new Set();
    if(this.selected){
      if(this.mode==="Ancestry")this.ancestry(this.selected).forEach(id=>active.add(id));
      else if(this.mode==="Direct"){active.add(this.selected);this.graph.nodes.find(n=>n.id===this.selected).dependencies.forEach(id=>active.add(id));this.graph.nodes.find(n=>n.id===this.selected).dependents.forEach(id=>active.add(id))}
    }
    const edgeLayer=el("g");
    const nodesById=new Map(this.graph.nodes.map(n=>[n.id,n]));
    const drawEdge=(source,target,activeEdge)=>{
      const a=positions.get(source),b=positions.get(target);
      const x1=a.x+cardW,y1=a.y+cardH/2,x2=b.x,y2=b.y+cardH/2;
      const mid=(x1+x2)/2;
      edgeLayer.append(el("path",{d:`M ${x1} ${y1} C ${mid} ${y1}, ${mid} ${y2}, ${x2} ${y2}`,
        fill:"none",stroke:activeEdge?"#2563eb":"#dce2ea","stroke-width":activeEdge?2.5:1,
        opacity:activeEdge?1:.45,"marker-end":"url(#arrow)"}));
    };
    const defs=el("defs"),marker=el("marker",{id:"arrow",markerWidth:8,markerHeight:8,refX:7,refY:4,orient:"auto"});
    marker.append(el("path",{d:"M0,0 L8,4 L0,8 Z",fill:"#2563eb"}));defs.append(marker);this.svg.append(defs);
    const allEdges=this.graph.edges;
    allEdges.forEach(edge=>{
      const activeEdge=this.mode==="All"||this.selected&&(edge.source===this.selected||edge.target===this.selected||
        (this.mode==="Ancestry"&&active.has(edge.source)&&active.has(edge.target)));
      drawEdge(edge.source,edge.target,Boolean(activeEdge));
    });
    this.svg.append(edgeLayer);
    this.graph.nodes.forEach(node=>{
      const p=positions.get(node.id), selected=node.id===this.selected, related=active.has(node.id);
      const g=el("g",{"data-node":node.id,tabindex:0,role:"button",
        "aria-label":`${node.id}: ${node.title}`});
      g.append(el("rect",{x:p.x,y:p.y,width:cardW,height:cardH,rx:10,
        fill:selected?"#dbeafe":nodeColors[node.kind],stroke:selected?"#2563eb":related?"#7aa6f7":"#d5dce6",
        "stroke-width":selected?3:related?2:1}));
      const id=el("text",{x:p.x+13,y:p.y+18,"font-size":10,"font-weight":700,fill:"#64748b"});
      id.textContent=node.id;g.append(id);
      const title=el("text",{x:p.x+13,y:p.y+42,"font-size":12,"font-weight":700,fill:"#1e293b"});
      title.textContent=node.title;g.append(title);
      if(this.interactiveIds.has(node.id)){
        g.append(el("circle",{cx:p.x+cardW-18,cy:p.y+15,r:5,fill:"#2563eb",stroke:"#fff","stroke-width":1}));
      }
      g.addEventListener("mouseenter",event=>{
        const tip=document.getElementById("dag-tooltip");
        tip.hidden=false;tip.textContent=`${node.id} · ${node.dependencies.length} dependencies\n${node.statement}`;
        tip.style.left=`${event.clientX+12}px`;tip.style.top=`${event.clientY+12}px`;
      });
      g.addEventListener("mouseleave",()=>{document.getElementById("dag-tooltip").hidden=true});
      g.addEventListener("keydown",event=>{if(event.key==="Enter")this.select(node.id)});
      this.svg.append(g);
    });
  }
}
