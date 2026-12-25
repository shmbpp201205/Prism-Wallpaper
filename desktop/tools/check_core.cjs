// Load the same unmodified Cubism Core as the wallpaper, and exercise the rig.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const base = path.resolve(__dirname, '../Prism');
const file = process.argv[2] || path.join(base, 'model/Prism.moc3');
const c = Function('exports', 'module', '__dirname', 'require', fs.readFileSync(path.join(base,'runtime/live2dcubismcore.min.js'),'utf8')+'\nreturn Live2DCubismCore;')(undefined,undefined,__dirname,require);
function run(){
  const src = fs.readFileSync(file);
  const data = src.buffer.slice(src.byteOffset, src.byteOffset + src.byteLength);
  c.Logging.csmSetLogFunction(console.log);
  if(c.Memory.initializeAmountOfMemory) c.Memory.initializeAmountOfMemory(1024 * 1024 * 80);
  const moc = c.Moc.fromArrayBuffer(data);
  assert(moc, 'Cubism Core rejected model');
  const consistency = moc.hasMocConsistency(data);
  console.log('Core',c.Version.csmGetVersion().toString(16),'valid', consistency, 'model',src.length);
  assert(consistency);
  const model = c.Model.fromMoc(moc);
  assert(model);
  model.update();
  const d = model.drawables;
  const p = model.parameters;
  console.log('Canvas',model.canvasinfo);
  console.log('Meshes',d.count,'vertices',d.vertexCounts.reduce((a,b)=>a+b,0),'triangles',d.indexCounts.reduce((a,b)=>a+b,0)/3);
  console.log('First vertex positions', d.vertexPositions[0].slice(0,8));
  console.log('Render order',Array.from(d.renderOrders).join(','));
  assert.equal(new Set(d.renderOrders).size,d.count,'Ambiguous drawable order');
  const positions = d.vertexPositions.map(a=>a.slice());
  const opacity = d.opacities.slice();
  const results = [];
  for(let i=0;i<p.count;i++){
    const changed = new Set();
    let delta = 0;
    for (const x of [p.minimumValues[i],p.maximumValues[i]]) {
      p.values.set(p.defaultValues);
      p.values[i] = x;
      model.update();
      for (let j=0;j<d.count;j++) {
        let diff = Math.abs(d.opacities[j]-opacity[j]);
        for(let k=0;k<positions[j].length;k++){
          diff=Math.max(diff,Math.abs(positions[j][k]-d.vertexPositions[j][k]));
        }
        assert(Number.isFinite(diff),`Bad vertex ${d.ids[j]}`);
        if(diff>1e-6)changed.add(d.ids[j]);
        delta=Math.max(delta,diff);
      }
    }
    console.log(p.ids[i],changed.size,'max delta',delta.toFixed(5),Array.from(changed).slice(0,4).join(' '));
    assert(changed.size, `Unused parameter ${p.ids[i]}`);
    results.push({id:p.ids[i],affected:[...changed],delta});
  }
  fs.writeFileSync('work/checks/core.json',JSON.stringify({valid:!!consistency,parameters:results,meshes:[...d.ids],masks:[...d.maskCounts]},null,2));
  model.release();
  moc._release();
}
setTimeout(run,500);
