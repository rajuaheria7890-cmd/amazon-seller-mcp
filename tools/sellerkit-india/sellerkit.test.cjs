const {test}=require('node:test')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8')
const src=read('app.js')
new Function(src)
const {parse,calculate,ratios,sample,defaults}=new Function(src.split("document.querySelectorAll('[data-icon]")[0]+'; return {parse,calculate,ratios,sample,defaults}')()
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
