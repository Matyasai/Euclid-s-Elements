export class Viewport {
  constructor(width, height, centerX = 0, centerY = 0, scale = 1) {
    this.width = width;
    this.height = height;
    this.centerX = centerX;
    this.centerY = centerY;
    this.scale = scale;
  }
  toScreen(point) {
    return [this.width / 2 + (point.x - this.centerX) * this.scale,
      this.height / 2 - (point.y - this.centerY) * this.scale];
  }
  toWorld(x, y) {
    return { x: this.centerX + (x - this.width / 2) / this.scale,
      y: this.centerY - (y - this.height / 2) / this.scale };
  }
  zoomAt(factor, x, y) {
    const before = this.toWorld(x, y);
    const scale = Math.max(this.scale * factor, 1e-6);
    return new Viewport(this.width, this.height,
      before.x - (x - this.width / 2) / scale,
      before.y + (y - this.height / 2) / scale, scale);
  }
}

export function boundsOf(elements) {
  const xs = [], ys = [];
  const add = p => { xs.push(p.x); ys.push(p.y); };
  for (const item of elements) {
    if (item.kind === "point") add(item);
    else if (item.kind === "segment") { add(item.p1); add(item.p2); }
    else if (item.kind === "circle") { add({x:item.center.x-item.radius,y:item.center.y-item.radius}); add({x:item.center.x+item.radius,y:item.center.y+item.radius}); }
    else if (item.kind === "triangle") item.vertices.forEach(add);
    else if (item.kind === "angle") add(item.vertex);
  }
  if (!xs.length) return {minX:-1,minY:-1,maxX:1,maxY:1};
  return {minX:Math.min(...xs),minY:Math.min(...ys),maxX:Math.max(...xs),maxY:Math.max(...ys)};
}

export function fitViewport(elements, width, height, padding = 36) {
  const b = boundsOf(elements);
  let dx = b.maxX - b.minX, dy = b.maxY - b.minY;
  if (dx < 1e-9) { b.minX -= .5; b.maxX += .5; dx = 1; }
  if (dy < 1e-9) { b.minY -= .5; b.maxY += .5; dy = 1; }
  const scale = Math.min(Math.max(width - padding * 2, 1) / dx,
    Math.max(height - padding * 2, 1) / dy);
  return new Viewport(width, height, (b.minX+b.maxX)/2,
    (b.minY+b.maxY)/2, Math.max(scale, 1e-6));
}
