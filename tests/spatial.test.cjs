const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../web/game.js'),'utf8');
const start=source.indexOf('function neonSpatialIndex(');
const end=source.indexOf('function traffic(',start);
assert.ok(start>=0&&end>start);
const ctx={};vm.runInNewContext(source.slice(start,end),ctx);
test('empty index',()=>assert.equal(ctx.neonSpatialIndex([],12).nearby(0,0,7).length,0));
test('nearby across negative cell boundary',()=>{
 const a={x:-.1,z:0},index=ctx.neonSpatialIndex([a],12);
 assert.ok(index.nearby(.1,0,1).includes(a));
});
test('distant cells excluded',()=>{
 const a={x:100,z:100},index=ctx.neonSpatialIndex([a],12);
 assert.equal(index.nearby(0,0,7).length,0);
});
test('moving item updates its cell',()=>{
 const a={x:0,z:0},index=ctx.neonSpatialIndex([a],12);
 a.x=100;index.update(a);
 assert.equal(index.nearby(0,0,1).length,0);
 assert.ok(index.nearby(100,0,1).includes(a));
});
test('repeated update has no duplicates',()=>{
 const a={x:1,z:1},index=ctx.neonSpatialIndex([a],12);
 index.update(a);index.update(a);
 assert.equal(index.nearby(1,1,1).length,1);
});
test('invalid positions skipped',()=>{
 const index=ctx.neonSpatialIndex([{x:NaN,z:0},null],12);
 assert.equal(index.nearby(0,0,8).length,0);
});
