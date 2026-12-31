const NS = "http://www.w3.org/2000/svg";
const $ = (name, attrs = {}) => {
  const node = document.createElementNS(NS, name);
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
  return node;
};

export class GeometrySvg {
  constructor(svg, onCoordinate) {
    this.svg = svg;
    this.onCoordinate = onCoordinate;
    this.steps = [];
    this.current = 0;
    this.viewport = null;
    this.grid = false;
    this.pan = null;
    svg.addEventListener("wheel", event => {
      event.preventDefault();
      const rect = svg.getBoundingClientRect();
      const factor = event.deltaY < 0 ? 1.12 : 1 / 1.12;
      this.viewport = this.viewport.zoomAt(factor, event.clientX - rect.left,
        event.clientY - rect.top);
      this.draw();
    }, {passive:false});
    svg.addEventListener("pointerdown", event => {
      this.pan = {x:event.clientX,y:event.clientY};
      svg.setPointerCapture(event.pointerId);
    });
    svg.addEventListener("pointermove", event => {
      const rect = svg.getBoundingClientRect();
      const world = this.viewport.toWorld(event.clientX - rect.left,
        event.clientY - rect.top);
      this.onCoordinate(`x: ${world.x.toFixed(2)} · y: ${world.y.toFixed(2)}`);
      if (this.pan) {
        const dx = event.clientX - this.pan.x, dy = event.clientY - this.pan.y;
        this.viewport.centerX -= dx / this.viewport.scale;
        this.viewport.centerY += dy / this.viewport.scale;
        this.pan = {x:event.clientX,y:event.clientY};
        this.draw();
      }
    });
    svg.addEventListener("pointerup", () => { this.pan = null; });
  }
  setProof(steps, current) {
    this.steps = steps;
    this.current = current;
    this.fit();
  }
  fit() {
    if (!this.steps.length) return;
    const rect = this.svg.getBoundingClientRect();
    const elements = this.steps.flatMap(step => step.elements);
    import("/viewport.js").then(({fitViewport}) => {
      this.viewport = fitViewport(elements, rect.width || 700,
        rect.height || 420);
      this.draw();
    });
  }
  toggleGrid() { this.grid = !this.grid; this.draw(); }
  draw() {
    const rect = this.svg.getBoundingClientRect();
    this.svg.setAttribute("viewBox", `0 0 ${rect.width} ${rect.height}`);
    this.svg.replaceChildren();
    if (!this.viewport || !this.current) return;
    const layers = {
      grid: this.layer("grid"), fill: this.layer("fill"),
      previous: this.layer("previous"), active: this.layer("active"),
      angles: this.layer("angles"), points: this.layer("points"),
      labels: this.layer("labels")
    };
    if (this.grid) this.drawGrid(layers.grid);
    const visible = this.steps.slice(0, this.current);
    const labels = this.pointLabels(visible);
    visible.forEach((step, index) => {
      const active = index === visible.length - 1;
      const tone = step.tone;
      for (const item of step.elements)
        if (item.kind === "triangle")
          this.drawTriangle(layers.fill, item, active, tone);
    });
    visible.forEach((step, index) => {
      const active = index === visible.length - 1;
      const tone = step.tone;
      for (const item of step.elements)
        if (item.kind !== "triangle")
          this.drawElement(active ? layers.active : layers.previous,
            item, active, tone);
    });
    visible.forEach(step => step.elements
      .filter(item => item.kind === "angle")
      .forEach(item => this.drawAngle(layers.angles, item,
        step.tone === "hypothetical")));
    visible.forEach(step => step.elements
      .filter(item => item.kind === "point")
      .forEach(item => this.drawPoint(layers.points, item)));
    this.drawLabels(layers.labels, labels);
  }
  layer(name) {
    const node = $("g", {"data-layer": name});
    this.svg.append(node);
    return node;
  }
  pointLabels(steps) {
    const names = ["A","B","C","D","E","F","G","H"];
    const labels = new Map();
    const add = p => {
      const key = `${p.x},${p.y}`;
      if (!labels.has(key)) labels.set(key, names[labels.size] || `P${labels.size+1}`);
    };
    steps.forEach(step => step.elements.forEach(item => {
      if (item.kind === "point") add(item);
      else if (item.kind === "segment") { add(item.p1); add(item.p2); }
      else if (item.kind === "circle") add(item.center);
      else if (item.kind === "triangle") item.vertices.forEach(add);
    }));
    return labels;
  }
  drawGrid(layer) {
    const bounds = this.viewportBounds();
    for (let x = Math.ceil(bounds.minX); x <= bounds.maxX; x++) {
      const [sx] = this.viewport.toScreen({x,y:0});
      layer.append($("line", {x1:sx,y1:0,x2:sx,y2:this.svg.clientHeight,
        stroke:"#edf1f5","stroke-width":1}));
    }
    for (let y = Math.ceil(bounds.minY); y <= bounds.maxY; y++) {
      const [,sy] = this.viewport.toScreen({x:0,y});
      layer.append($("line", {x1:0,y1:sy,x2:this.svg.clientWidth,y2:sy,
        stroke:"#edf1f5","stroke-width":1}));
    }
  }
  viewportBounds() {
    const a = this.viewport.toWorld(0,0), b = this.viewport.toWorld(
      this.svg.clientWidth,this.svg.clientHeight);
    return {minX:Math.min(a.x,b.x),maxX:Math.max(a.x,b.x),
      minY:Math.min(a.y,b.y),maxY:Math.max(a.y,b.y)};
  }
  drawTriangle(layer, item, active, tone) {
    const points = item.vertices.map(p => this.viewport.toScreen(p).join(",")).join(" ");
    layer.append($("polygon", {points, fill:tone === "hypothetical" ? "#fecaca" : "#dbeafe",
      "fill-opacity":active ? ".28" : ".10", stroke:tone === "hypothetical" ? "#be123c" : "#2563eb",
      "stroke-width":active ? 2.8 : 1.2}));
  }
  drawElement(layer, item, active, tone) {
    const color = tone === "hypothetical" ? "#be123c" : active ? "#2563eb" : "#94a3b8";
    if (item.kind === "segment") {
      const p1=this.viewport.toScreen(item.p1), p2=this.viewport.toScreen(item.p2);
      layer.append($("line",{x1:p1[0],y1:p1[1],x2:p2[0],y2:p2[1],
        stroke:color,"stroke-width":active?3:1.4,"stroke-linecap":"round",
        "stroke-dasharray":tone==="hypothetical"?"8 5":""}));
    } else if (item.kind === "circle") {
      const p=this.viewport.toScreen(item.center), r=item.radius*this.viewport.scale;
      layer.append($("circle",{cx:p[0],cy:p[1],r,fill:"none",stroke:color,
        "stroke-width":active?2.4:1.2,"stroke-dasharray":"7 5"}));
    } else if (item.kind === "line") {
      const clipped=this.clipLine(item);
      if (clipped) {
        const p1=this.viewport.toScreen(clipped[0]),p2=this.viewport.toScreen(clipped[1]);
        layer.append($("line",{x1:p1[0],y1:p1[1],x2:p2[0],y2:p2[1],
          stroke:color,"stroke-width":1.2,"stroke-dasharray":"8 5"}));
      }
    } else if (item.kind === "point") this.drawPoint(layer,item);
  }
  clipLine(item) {
    const b=this.viewportBounds(), points=[];
    if (Math.abs(item.b)>1e-12) {
      for (const x of [b.minX,b.maxX]) {
        const y=-(item.a*x+item.c)/item.b;
        if (y>=b.minY-1e-9 && y<=b.maxY+1e-9) points.push({x,y});
      }
    }
    if (Math.abs(item.a)>1e-12) {
      for (const y of [b.minY,b.maxY]) {
        const x=-(item.b*y+item.c)/item.a;
        if (x>=b.minX-1e-9 && x<=b.maxX+1e-9) points.push({x,y});
      }
    }
    const unique=[]; points.forEach(p=>{if(!unique.some(q=>Math.hypot(p.x-q.x,p.y-q.y)<1e-7))unique.push(p)});
    return unique.length>=2 ? [unique[0],unique[1]] : null;
  }
  drawAngle(layer,item,hypothetical) {
    const v=this.viewport.toScreen(item.vertex), p1=this.viewport.toScreen(item.p1),
      p2=this.viewport.toScreen(item.p2);
    const r=Math.max(5,Math.min(18,Math.hypot(p1[0]-v[0],p1[1]-v[1])*.25));
    const color=hypothetical?"#be123c":"#2563eb";
    if (item.is_right_angle) {
      const a=Math.atan2(v[1]-p1[1],p1[0]-v[0]);
      const b=Math.atan2(v[1]-p2[1],p2[0]-v[0]);
      const base=Math.abs(b-a)>Math.PI?Math.max(a,b):Math.min(a,b);
      const pts=[0,1,2].map(i=>{
        const angle=base+i*Math.PI/2;
        return [v[0]+Math.cos(angle)*r,v[1]-Math.sin(angle)*r];
      });
      layer.append($("polyline",{points:pts.map(p=>p.join(",")).join(" "),fill:"none",
        stroke:color,"stroke-width":2}));
    } else {
      const a1=Math.atan2(v[1]-p1[1],p1[0]-v[0]),a2=Math.atan2(v[1]-p2[1],p2[0]-v[0]);
      layer.append($("path",{d:`M ${v[0]+r*Math.cos(a1)} ${v[1]-r*Math.sin(a1)} A ${r} ${r} 0 ${Math.abs(a2-a1)>Math.PI?1:0} 0 ${v[0]+r*Math.cos(a2)} ${v[1]-r*Math.sin(a2)}`,
        fill:"none",stroke:color,"stroke-width":2}));
    }
  }
  drawPoint(layer,item) {
    const p=this.viewport.toScreen(item);
    layer.append($("circle",{cx:p[0],cy:p[1],r:4,fill:"#2563eb",stroke:"#fff","stroke-width":1}));
  }
  drawLabels(layer,labels) {
    labels.forEach((label,key)=>{
      const [x,y]=key.split(",").map(Number), p=this.viewport.toScreen({x,y});
      const text=$("text",{x:p[0]+11,y:p[1]-11,"font-size":11,"font-weight":700,
        fill:"#1e293b","paint-order":"stroke",stroke:"#fff","stroke-width":4});
      text.textContent=label; layer.append(text);
    });
  }
}
