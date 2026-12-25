const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../web/game.js'),'utf8');
function section(start,end){
  const a=source.indexOf('function '+start+'('), b=source.indexOf('function '+end+'(',a+1);
  assert.ok(a>=0&&b>a,start);
  return source.slice(a,b);
}
const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
function movementContext(blocked=false){
  const ctx={dist:distance,slide:(a,x,z)=>{if(!blocked){a.x+=x;a.z+=z;}}};
  vm.runInNewContext(section('steer','cityTrafficDemand'),ctx);
  return ctx;
}
for(const fps of [30,60,90,144,240,360]){
  for(const [x,z] of [[0,100],[100,0],[60,80],[-60,-80]]){
    test('walking '+fps+' FPS toward '+x+','+z,()=>{
      const ctx=movementContext(),a={x:0,z:0,walk:0},b={x,z};
      for(let n=0;n<fps;n++)ctx.steer(a,b,1.65,1/fps);
      assert.ok(Math.abs(distance(a,{x:0,z:0})-1.65)<1e-7);
      assert.ok(a.walk>0);
    });
  }
}
test('blocked actors do not move through obstacles',()=>{
  const ctx=movementContext(true),a={x:0,z:0,walk:0};
  ctx.steer(a,{x:5,z:0},1.65,.016);
  assert.equal(a.x,0);assert.equal(a.z,0);
});
for(const [hour,target] of [[7,'home'],[10,'work'],[18,'shop'],[23,'home']]){
  test('daily schedule at '+hour,()=>{
    let destination;
    const ctx={simTime:(hour-6)*25,dist:distance,steer:(_,p)=>{destination=p;}};
    vm.runInNewContext(section('walkDaySchedule','advanceDistantCivilian'),ctx);
    const schedule={home:{x:1,z:0},work:{x:2,z:0},shop:{x:3,z:0},offset:0};
    ctx.walkDaySchedule({x:0,z:0,daySchedule:schedule},.1);
    assert.equal(destination,schedule[target]);
  });
}
for(const [start,end,centers,widths] of [[0,20,[],[]],[0,20,[10],[4]],[0,20,[5,15],[2,2]],[0,20,[0,20],[4,4]]]){
  test('sidewalk segments '+JSON.stringify(centers),()=>{
    const ctx={};vm.runInNewContext(section('sidewalkSegments','buildStreetLife'),ctx);
    const segments=ctx.sidewalkSegments(start,end,centers,widths);
    let previous=start;
    for(const [a,b] of segments){
      assert.ok(a>=previous&&b<=end&&b>a);previous=b;
      for(let i=0;i<centers.length;i++)assert.ok(b<=centers[i]-widths[i]/2||a>=centers[i]+widths[i]/2);
    }
  });
}
