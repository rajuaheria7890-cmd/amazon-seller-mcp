const {test}=require('node:test')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8')
const src=read('app.js')
new Function(src)
const {parse,calculate,ratios,sample,defaults,reconcile,replenish,inspectCopy}=new Function(src.split("document.querySelectorAll('[data-icon]")[0]+'; return {parse,calculate,ratios,sample,defaults,reconcile,replenish,inspectCopy}')()
test('static assets resolve',()=>{
 for (const f of ['style.css','app.js','parcel.svg']){
  assert.ok(read('index.html').includes('"'+f+'"'))
  assert.ok(read(f).length)
 }
})
test('sample order profit and break-even ACoS',()=>{
 const x=calculate('profit',defaults.profit)
 assert.equal(x.net,150)
 assert.equal(x.extra[0][1],'36.1%')
})
test('loss and zero revenue',()=>{
 assert.equal(calculate('profit',[299,...defaults.profit.slice(1)]).net,-50)
 assert.equal(calculate('profit',Array(8).fill(0)).extra[0][1],'N/A')
})
test('returns, RTO and reimbursement',()=>assert.equal(calculate('returns',defaults.returns).net,805))
test('reject excess write-offs',()=>assert.throws(()=>calculate('returns',[1,1,1,1,2,0,3,0])))
test('sample ads',()=>{
 const data=parse(sample)
 assert.equal(data.length,4)
 const sum=i=>data.reduce((s,r)=>s+r[i],0)
 assert.deepEqual([sum(3),sum(4),sum(5)],[82,153,4])
 assert.deepEqual(ratios(sum(4),sum(6)),['10.2%','9.78×'])
})
test('quoted CSV and optional sales',()=>{
 const row=parse('Keyword,Clicks,Spend,Purchases\n"test, 2",3,"1,000",1')[0]
 assert.equal(row[0],'test, 2')
 assert.equal(row[4],1000)
 assert.equal(row[6],null)
 assert.deepEqual(ratios(0,null),['—','—'])
})
test('invalid files and fractional clicks',()=>{
 assert.throws(()=>parse('invalid'))
 assert.throws(()=>parse('Keyword,Clicks,Spend,Purchases\nbag,1.5,20,1'))
})

test('payout and unverified bank credit',()=>assert.deepEqual(reconcile([0,10000,200,500,1600,100,300,7700,null]),{expected:7700,gap:0,bankGap:null}))
test('negative opening and bank shortfall',()=>assert.deepEqual(reconcile([-20,150,0,0,10,0,0,125,100]),{expected:120,gap:5,bankGap:-25}))
test('stock reservation and reorder',()=>{
 const x=replenish([20,4,60,30,5,3,7,0,120])
 assert.deepEqual([x.free,x.trigger,x.cover,x.buy,x.cash],[16,16,8,14,1680])
})
test('incoming stock stays separate',()=>{
 const x=replenish([2,1,60,30,5,3,7,30,120])
 assert.deepEqual([x.free,x.buy,x.short],[1,0,true])
})
test('invalid counts and zero sales',()=>{
 assert.throws(()=>replenish([1,2,3,4,5,1,2,3,4]))
 assert.equal(replenish([1,0,0,7,5,1,2,3,4]).cover,null)
})
test('copy flags and duplicate bullets',()=>{
 const r=inspectCopy('Waterproof Bag','Front zip\nfront zip','','bag, tote')
 assert.match(r[1][1],/duplicate/)
 assert.equal(r[3][1],'waterproof')
 assert.equal(r[4][1],'tote')
})
test('empty copy',()=>assert.match(inspectCopy('','','','')[0][1],/Add/))
