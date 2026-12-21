const fs=require('node:fs'),assert=require('node:assert/strict');
function node(){return {value:'25',validity:{valid:true},children:[],append(x){this.children.push(x)},replaceChildren(){this.children=[]},click(){this.onclick()}}}
const ids={};
global.document={getElementById:id=>ids[id]??=node(),createElement:node};
const script=fs.readFileSync(__dirname+'/TargetReview.html','utf8').split('<script>')[1].split('</script>')[0];
const {parse,load,draw}=Function(script+';return {parse,load,draw}')();
const metrics=()=>ids.cards.children.map(x=>x.children[0].textContent);
assert.deepEqual(metrics(),['₹83.00',2,'₹41.50',1]);
ids.only.checked=true;draw();assert.equal(ids.rows.children.length,1);
ids.limit.value='20';draw();assert.equal(ids.rows.children.length,2);
ids.only.checked=false;ids.limit.value='25';
const head='Keyword,Target match type,Clicks,Total cost (INR),Purchases\n';
assert.equal(parse(head+'"a,b",Exact,2,20,0')[0].k,'a,b');
for(const line of ['x,Exact,2,3,','x,Exact,1,-1,0'])assert.throws(()=>parse(head+line));
load(head+'x,Exact,2,3,1\nx,Exact,1,1,0','test');assert.match(ids.msg.textContent,/Repeated/);
load("Keyword,Target match type,Total cost (INR),Purchases\nitem,Exact,25,0","test");assert.deepEqual(metrics(),["₹25.00",0,"—",1]);assert.equal(ids.rows.children[0].children[3].textContent,"—");
for(const path of process.argv.slice(2)){
 load(fs.readFileSync(path,'utf8'),path);
 assert.ok(ids.rows.children.length);console.log(ids.msg.textContent,metrics())
}
console.log('Passed')
