
const $=id=>document.getElementById(id),repo='https://github.com/rajuaheria7890-cmd/amazon-seller-mcp'
const tools={profit:'Profit Calculator',ads:'Ads Analyser',returns:'Return Loss',settlement:'Settlement',stock:'Stock Planner',quality:'Listing Checker',research:'Listing Research',mcp:'Seller MCP'}
const paths={settlement:'M3 6h18v14H3zM3 6l14-4v4M21 11h-7v5h7',stock:'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10',quality:'M5 3h14v18H5zM8 9l2 2 5-5M8 16h8',profit:'M6 2h12q2 0 2 2v16q0 2-2 2H6q-2 0-2-2V4q0-2 2-2M8 7h8M8 12h.1m4 0h.1m4 0h.1M8 17h.1m4 0h.1m4 0h.1',ads:'M21 12a9 9 0 1 1-9-9M17 12a5 5 0 1 1-5-5M12 12l6-6V3l3-2v3h2l-2 2h-3',returns:'M4 10a9 9 0 1 1 1 7M3 4v7h7M12 7v5l3 2',research:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15 15l6 6M7 10h6m-3-3v6',mcp:'M7 3v5m6-5v5M4 8h12v3a6 6 0 0 1-12 0zM10 17v1a4 4 0 0 0 8 0v-2h3',reset:'M3 4v7h7M4 10a9 9 0 1 1 1 7',download:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',shield:'M12 2l8 3v6q0 7-8 11Q4 18 4 11V5zM8 11l3 3 5-5',github:'M9 22v-4c-4 1-4-2-6-2m12 6v-4q0-2-1-2c7-1 8-7 5-10l-.2-4-4 2a10 10 0 0 0-6 0L5 2v4c-3 3-2 9 5 10q-1 0-1 2'}
const icon=k=>`<i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[k]}"/></svg></i>`
const money=n=>n.toLocaleString('en-IN',{style:'currency',currency:'INR'}),pct=n=>(100*n).toFixed(1)+'%',row=(k,v,c)=>`<div class="row"><span>${c?'<i class="dot" style="background:'+c+'"></i>':''}${k}</span><b>${v}</b></div>`
function download(name,rows){
const csv=rows.map(r=>r.map(x=>'"'+(typeof x==='string'&&/^\s*[=+@-]/.test(x)?"'":"")+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
const defaults={profit:[499,180,62,55,12,30,10,0],returns:[5,3,90,75,1,0,180,50]}
const labels={profit:['Selling price','Product cost','Amazon fees','Shipping cost','Packaging','Ad spend','Return allowance','Net tax cost'],returns:['Customer returns','RTO parcels','Cost per return','Cost per RTO','Returns written off','RTOs written off','Unit product cost','Total reimbursements']}
const state={}
function calculate(k,a){
if(k==='profit'){
const [price,product,fees,ship,pack,ads,allow,tax]=a,cost=product+fees+ship+pack+ads+allow+tax,net=price-cost,cap=net+ads
return {net,cost,base:price,parts:[['Product cost',product],['Amazon fees',fees],['Shipping & packing',ship+pack],['Advertising',ads],['Returns & tax',allow+tax]],extra:[['Break-even ACoS',cap>=0&&price?pct(cap/price):'N/A'],['Max ad spend per order',cap>=0?money(cap):'No headroom']]}}
const [r,t,rc,tc,rw,tw,unit,credit]=a
if(rw>r||tw>t)throw Error('Written-off counts cannot exceed the corresponding parcel counts.')
const cost=r*rc+t*tc+(rw+tw)*unit
return {net:cost-credit,cost,base:r+t,parts:[['Return charges',r*rc],['RTO charges',t*tc],['Return write-offs',rw*unit],['RTO write-offs',tw*unit]],extra:[['Reimbursements',money(credit)],['Net cost per parcel',r+t?money((cost-credit)/(r+t)):'N/A']]}}
let wanted='50',orderCount='100'
function calculator(k){
const p=k==='profit',values=state[k]??=defaults[k].slice(),counts=i=>!p&&[0,1,4,5].includes(i)
$('view').innerHTML=`<div class="grid"><div class="card"><div class="heading"><h2>${tools[k]}${p?'':' Calculator'}</h2><button class="secondary" id="reset">${icon('reset')}Reset</button></div><p class="hint">Sample values · ${p?'Enter costs for one order.':'Use totals for one period. RTO means return to origin.'}</p><div class="fields">${labels[k].map((name,i)=>`<label>${name}<span class="input">${counts(i)?'':'₹'}<input type="number" inputmode="${counts(i)?'numeric':'decimal'}" min="0" max="99999999" step="${counts(i)?1:0.01}" placeholder="0" value="${values[i]}"></span></label>`).join('')}</div><div class="actions"><button id="export" class="btn">${icon('download')}Download CSV</button><button class="secondary" id="clear">Clear all</button></div><p class="hint note">${p?'Use actual fees from your settlement. Enter only costs not already deducted.':'Include unrecovered shipping, packing and fees in each average cost. Count only unsellable or missing units as write-offs.'} <a href="#guide">How it works</a></p></div><div class="card results"><div aria-live="polite" id="out"></div><div class="line"></div><label>${p?'Desired profit per order (₹)':'Total orders in this period'}<span class="input"><input id="target" type="number" inputmode="decimal" min="${p?0:1}" max="99999999" required step="${p?'0.01':'1'}" value="${p?wanted:orderCount}"></span></label><div id="advice" aria-live="polite"></div><button class="secondary" id="use" hidden></button></div></div>`
const fields=[...document.querySelectorAll('.fields input')]
function refresh(){
try{
$('use').hidden=true;$('advice').textContent=''
if(p)wanted=$('target').value;else orderCount=$('target').value
fields.forEach((f,i)=>values[i]=f.value)
if(fields.some(f=>!f.validity.valid))throw Error('Check highlighted values. Use non-negative amounts and whole parcel counts.')
const {net,cost,base,parts,extra}=calculate(k,values.map(Number))
let pos=0,colors=['#274864','#4d8ee5','#efa44b','#9374d9','#28ada3']
let stops=parts.map(([,n],i)=>colors[i]+' '+pos+'% '+(pos+=cost?n/cost*100:0)+'%')
let title=p?(net<0?'Estimated loss':'Estimated profit'):(net<0?'Net recovery':'Net return loss')
$('out').innerHTML=`<h2>${title}</h2><div class="metric ${(p?net<0:net>0)?'loss':''}"><span class="value" style="color:inherit">${money(Math.abs(net))}</span><span class="tag">${p?(base?pct(net/base)+' margin':'No sales'):base+' parcels'}</span></div><div class="line"></div><h3>Cost breakdown</h3><div class="break"><div class="ring" style="background:${cost?'conic-gradient('+stops.join(',')+')':'#e4eaee'}"><div class="hole">${p?'Total cost':'Gross cost'}<strong>${money(cost)}</strong></div></div><div class="legend">${parts.map(([s,n],i)=>row(s,money(n),colors[i])).join('')}</div></div><div class="stats">${extra.map(([s,n])=>row(s,n)).join('')}</div>`
let plan=[]
if(!$('target').checkValidity()||(!p&&+orderCount<base)){
$('advice').textContent=p?'Enter a non-negative profit goal.':'Total orders must be positive and cover all returned parcels.'
}else{
const budget=Math.round((net+Number(values[5])-Number(wanted))*100)/100
const allowance=Math.round(net/Number(orderCount)*100)/100
plan=p?[['Desired profit',Number(wanted)],['Target CPA ceiling',budget>=0?budget:'Goal exceeds pre-ad profit']]:[['Total orders',Number(orderCount)],['Net cost per order',allowance]]
$('advice').innerHTML=row(plan[1][0],typeof plan[1][1]==='number'?money(plan[1][1]):plan[1][1])+ '<p class="hint">'+(p?'Assumes one unit per ad purchase. Replaces the current ad spend in this estimate.':'Divide net loss by all orders, including successful deliveries.')+'</p>'
if(p?budget>0&&budget<=99999999:allowance>=0&&allowance<=99999999&&base>0){
$('use').hidden=false;$('use').textContent=p?'Use target in Ads Analyser →':'Use allowance in Profit Calculator →'
$('use').onclick=()=>{if(p){goal=budget.toFixed(2);location.hash='ads'}else{state.profit??=defaults.profit.slice();state.profit[6]=allowance.toFixed(2);location.hash='profit'}}
}}
$('export').disabled=false;$('export').onclick=()=>download(k,[['Metric','Value'],...labels[k].map((s,i)=>[s,+values[i]]),['Gross cost',cost.toFixed(2)],[p?'Profit (signed)':'Loss (signed)',net.toFixed(2)],...extra,...plan])
}catch(e){$('out').textContent=e.message;$('export').disabled=true}}
$('target').oninput=refresh;fields.forEach(f=>f.oninput=refresh);$('reset').onclick=()=>{if(p)wanted='50';else orderCount='100';state[k]=defaults[k].slice();calculator(k)};$('clear').onclick=()=>{$('target').value='';fields.forEach(f=>f.value='');refresh();fields[0].focus()};refresh()}


const sample='Keyword,Match type,Clicks,Total cost (INR),Purchases,State,Sales (INR)\ninsulated tote,Exact,24,44,3,Enabled,1197\nlunch tote,Phrase,20,39,0,Enabled,0\nprinted lunch bag,Exact,3,5,0,Enabled,0\nthermal bag,Broad,35,65,1,Paused,299'
function parse(s){
s=s.replace(/^\ufeff/,'').trim()
let rows=[],r=[],v='',q=false,sep=s.split(/\r?\n/)[0].includes('\t')?'\t':s.split(/\r?\n/)[0].includes(';')?';':','
for(let i=0;i<=s.length;i++){
const c=s[i]??'\n'
if(c==='"'){if(q&&s[i+1]==='"'){v+='"';i++}else q=!q}
else if(!q&&(c===sep||c==='\n')){r.push(v.trim());v='';if(c==='\n'){if(r.some(Boolean))rows.push(r);r=[]}}
else v+=c}
if(q||rows.length<2)throw Error('Choose a CSV with a header and at least one complete row.')
const h=rows.shift().map(t=>t.toLowerCase().replace(/[^a-z0-9]/g,'')),find=(...aliases)=>h.findIndex(x=>aliases.includes(x))
const key=find('keyword','keywordtext','targeting','target','customersearchterm','searchterm'),match=find('matchtype','targetmatchtype'),click=find('clicks'),spend=find('spend','spendinr','cost','totalcostinr','totalcost','costinr'),orders=find('orders','purchases','7daytotalorders','14daytotalorders','7dayorders','14dayorders','7daytotalorders','totalorders','7daytotalordersunits','7daypurchases','14daypurchases'),status=find('state','status','keywordstate'),sales=find('sales','salesinr','attributedsales','totalsales','totalsalesinr','7daytotalsales','14daytotalsales','7daytotalsalesinr','14daytotalsalesinr')
if([key,click,spend,orders].includes(-1))throw Error('Missing columns. Include Keyword, Clicks, Spend (INR) and Purchases. See sample CSV.')
return rows.map((r,i)=>{
function num(j){let v=(r[j]||'').replace(/[₹,\s]/g,'');if(!/^\d+(\.\d+)?$/.test(v)||!Number.isFinite(+v)||(j!==spend&&j!==sales&&!Number.isSafeInteger(+v)))throw Error('Check counts and INR spend in row '+(i+2));return +v}
if(!r[key]||r.length!==h.length)throw Error('Check CSV columns in row '+(i+2))
return [r[key],r[match]||'—',r[status]||'—',num(click),num(spend),num(orders),sales<0?null:num(sales)]})}
let data=parse(sample),source='Sample data',goal='25'
function ratios(cost,sales){
return [sales>0?pct(cost/sales):'—',sales!==null&&cost>0?(sales/cost).toFixed(2)+'×':'—']}
function ads(){
$('view').innerHTML=`<section class="card"><div class="heading"><h2>Ads Analyser</h2><button class="secondary" id="demo">Reset demo</button></div><p class="hint">Compare each target with your cost per purchase goal. Include Sales (INR) for ACoS and ROAS. Use a completed attribution window.</p><div class="grid wide"><div><label>Amazon Ads targeting CSV · INR<input id="upload" class="upload" type="file" accept=".csv,.tsv,text/csv"></label><button class="secondary" id="template">${icon('download')}Sample CSV</button></div><label>Target cost per purchase<span class="input">₹<input id="goal" type="number" min="0.01" step="0.01" required value="${goal}"></span></label></div><p id="error" class="warn" role="alert"></p><div id="review"></div></section>`
function render(){
goal=$('goal').value
if(!$('goal').checkValidity()){$('review').textContent='Enter a positive CPA goal.';return}
const head=['Keyword','Match','State','Clicks','Spend','Purchases','Sales','ACoS','ROAS','CPA','Review']
const rows=data.map(a=>{const [,,,,s,n]=a;return [...a.slice(0,6),a[6]??'—',...ratios(s,a[6]),n?money(s/n):'—',n?s/n<=+goal?'Within goal':'Above goal':s>=+goal?'Check spend':'Low data']})
$('review').innerHTML=`<div class="line"></div><h3 id="name"></h3><p id="totals"></p><div class="kpis" id="summary"></div><div class="actions"><select class="secondary" aria-label="Filter review" id="filter"><option>All targets</option><option>Check spend</option><option>Above goal</option><option>Within goal</option><option>Low data</option></select><button class="btn" id="save">Download review</button></div><div class="scroll wide"><table id="table"></table></div><p class="hint note">Check spend flags rows with zero purchases and spend at or above your goal. Review traffic and delayed purchases before changing bids. Paused targets are included.</p>`
$('name').textContent=source
function draw(){
const shown=rows.filter(a=>!$('filter').selectedIndex||a[10]===$('filter').value),t=$('table')
t.innerHTML=''
const sum=i=>shown.reduce((s,a)=>s+a[i],0)
$('totals').textContent=shown.length+' targets · '+sum(3)+' clicks · '+money(sum(4))+' spent · '+sum(5)+' purchases'
const revenue=shown.length&&typeof shown[0][6]==='number'?sum(6):null
const [acos,roas]=ratios(sum(4),revenue)
$('summary').innerHTML=shown.length?[['Cost per purchase',sum(5)?money(sum(4)/sum(5)):'—'],['Zero-order spend',money(shown.reduce((n,r)=>n+(r[5]?0:r[4]),0))],['ACoS',acos],['ROAS',roas]].map(([label,v])=>'<div>'+label+'<strong>'+v+'</strong></div>').join(''):'No matching targets'
;[head,...shown.slice(0,300)].forEach((a,i)=>{const tr=t.insertRow();a.forEach((x,j)=>{const c=document.createElement(i?'td':'th');c.textContent=i&&(j===4||j===6&&x!=='—')?money(x):x;tr.append(c)})})
if(shown.length>300)$('totals').textContent+=' · Showing first 300. Download for all rows.'
$('save').onclick=()=>download('ads-review',[head,...shown]);$('save').disabled=!shown.length}
$('filter').onchange=draw;draw()}
$('goal').oninput=render;$('demo').onclick=()=>{goal='25';data=parse(sample);source='Sample data';ads()}
$('template').onclick=()=>download('sample-targets',sample.split('\n').map(x=>x.split(',')))
$('upload').onchange=async e=>{const f=e.target.files[0];if(!f)return
try{if(f.size>5000000)throw Error('Choose a CSV under 5 MB.');const rows=parse(await f.text());if(!e.target.isConnected)return;data=rows;source=f.name;$('error').textContent='';render()}catch(err){$('error').textContent=err.message+' Previous data remains below.'}}
render()}
const link=(path,label)=>`<a class="btn" target="_blank" rel="noopener" href="${repo+path}">${label} ↗</a>`
let product='10L printed insulated lunch bag, one main compartment, front zip pocket, ₹299',keywords='office lunch bag, insulated tiffin bag'
function research(){
$('view').innerHTML=`<div class="grid"><div class="card"><h2>Listing Research</h2><p class="hint">Build a prompt for your preferred research assistant. Use public product details only.</p><label class="wide">Product, features and price<textarea id="product"></textarea></label><label>Keywords to check<textarea style="min-height:80px" id="keywords"></textarea></label><div class="actions">${link('/tree/main/skills/amazon-india-listing-research','View GitHub skill')}</div></div><div class="card"><h2>Research prompt</h2><textarea readonly id="prompt" aria-label="Research prompt" rows="12"></textarea><button id="copy" class="btn">Copy prompt</button></div></div>`
$('product').value=product;$('keywords').value=keywords
function update(){product=$('product').value;keywords=$('keywords').value;$('copy').textContent='Copy prompt';$('prompt').value=`Research comparable Amazon.in products for ${product||'[product details]'}. Check these keywords: ${keywords||'[suggest relevant terms]'}. Compare up to 10 close matches with date, URLs, prices, sizes, ratings and recurring review concerns. Separate observations from assumptions. Report access gaps and never invent volume, sales, bids or reviews. Suggest relevant search terms by intent, a clear English title, five bullets, and a photo checklist. Only claim supported features. Flag missing measurements and compliance questions. Recommend one measurable test. Research only. Do not change listings, prices or ads.`}
$('product').oninput=$('keywords').oninput=update;update()
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('prompt').value);$('copy').textContent='Copied'}catch{$('prompt').select();$('copy').textContent='Text selected · Copy manually'}}}
function mcp(){$('view').innerHTML=`<div class="grid"><section class="card"><h2>Amazon Seller MCP</h2><p class="note">Connect a compatible AI assistant to your own seller tools. Start with sample data on your computer.</p><div class="actions">${link('','Open GitHub')}${link('/blob/main/SETUP.md','Setup guide')}</div></section><section class="card"><h3>Try the local demo</h3><p>Download and extract the repository. Open a terminal inside the project folder with Python 3.11 or 3.12.</p><div class="stats wide"><code>python quickstart.py</code></div><p class="note">Follow the setup guide for live access. Keep credentials in your own secure environment. Never paste keys into this page or public issues.</p></section></div>`}
function guide(){$('view').innerHTML='<section class="card"><h2>How to use SellerKit</h2>'+[
['Profit per order','Replace the example amounts with actual costs for one unit. Blank fields count as zero. Profit equals selling price less all seven costs. Margin divides profit by selling price. The chart shows costs only. Use a consistent tax basis and include only net tax costs not already counted. Estimates exclude any unentered overhead.'],
['Break-even advertising','Maximum ad spend equals price less all other costs. Divide it by selling price for break-even ACoS. A negative pre-ad margin leaves no ad budget.'],
['Keyword review','Import a UTF-8 INR targeting CSV with Keyword, Clicks, Spend and Purchases. Match type and State are optional. Each row is reviewed separately. CPA equals spend divided by purchases. ACoS divides spend by attributed sales. ROAS divides attributed sales by spend. A dash means a missing column or a zero denominator. Use the same attribution window for sales and orders.'],
['Return loss','Separate delivered orders returned by customers from undelivered RTO parcels. Multiply each count by its average unrecovered charges, add inventory written off at cost, then deduct reimbursements once. Divide net loss by all orders in the same period to estimate the per-order return allowance.'],
['Settlement reconciliation','Opening balance plus sales and other credits minus refunds, fees, other deductions and closing reserves gives the expected payout. Avoid counting charges twice. Leave the bank credit blank until verified.'],
['Inventory planning','Subtract reserved units from physical stock. The reorder point covers supplier lead time plus safety days. Target stock adds one review interval. Subtract free units and confirmed incoming stock from that target.'],
['Listing checks','Compare your copy with optional phrases and check repeated lines and selected claims. Text matching cannot certify compliance.'],
['Privacy and storage','Inputs and imported files stay in this tab and reset on reload. Download a CSV to keep your calculations. Research prompts are only shared if you paste them elsewhere. No seller account is connected.']].map(([a,b],i)=>`<details ${i?'':'open'}><summary>${a}</summary><p>${b}</p></details>`).join('')+'</section>'}
function discover(k){
const local=['/tree/main/tools/sellerkit-india','SellerKit India','Download the browser tools and inspect the calculations.']
const resources={settlement:local,stock:local,quality:local,ads:['/tree/main/tools/target-review','Offline keyword review','Review targets locally with the downloadable HTML tool.'],research:['/tree/main/skills/amazon-india-listing-research','Amazon India listing skill','Explore the research instructions and adapt them to your catalogue.'],mcp:['/blob/main/SETUP.md','Seller MCP setup','Try sample orders before connecting your own account.'],profit:['','Amazon Seller MCP','Explore order reports and SKU checks for your own Amazon.in account.'],returns:['','Amazon Seller MCP','Explore the order tools and try a local demo with sample data.']}
const [path,title,detail]=resources[k]||resources.profit
$('resources').innerHTML=`<div><small>OPEN SOURCE ON GITHUB</small><h3><a href="${repo+path}" target="_blank" rel="noopener">${title} ↗</a></h3><p>${detail}</p></div><div class="follow"><a class="secondary" href="${repo}" target="_blank" rel="noopener">${icon('github')} View repository ↗</a><small>Found it useful? A GitHub star helps others discover it.</small></div>`
$('share').onclick=async()=>{const url=location.origin+location.pathname+'#'+k
try{await navigator.clipboard.writeText(url);$('share').textContent='Link copied ✓'}catch{$('fallback').hidden=false;$('fallback').value=url;$('fallback').select()}}
$('share').textContent='Copy tool link';$('fallback').hidden=true
}

function reconcile([opening,sales,credits,refunds,fees,other,held,transfer,bank]){
 const expected=Math.round((opening+sales+credits-refunds-fees-other-held)*100)/100
 return {expected,gap:Math.round((transfer-expected)*100)/100,bankGap:bank===null?null:Math.round((bank-transfer)*100)/100}
}
function replenish([stock,reserved,sold,days,lead,buffer,cycle,incoming,cost]){
 if(reserved>stock)throw Error('Reserved units cannot exceed physical stock.')
 if(days<1||cycle<1)throw Error('Sales period and review interval must be at least one day.')
 const free=stock-reserved, rate=sold/days, trigger=Math.ceil(sold*(lead+buffer)/days)
 const target=Math.ceil(sold*(lead+buffer+cycle)/days),buy=Math.max(0,target-free-incoming)
 return {free,rate,trigger,target,buy,cash:buy*cost,cover:sold?free/rate:null,short:free<Math.ceil(sold*lead/days)}
}
const plans={
 settlement:{title:'Settlement Analyser',note:'Use one closed payout period. Enter deductions as positive amounts. Only the opening balance can be negative.',labels:['Opening balance','Sales credits','Other credits','Refunds','Fees incl. shipping','Other deductions','Closing balance held','Transfer initiated','Bank credit (optional)'],sample:[0,10000,200,500,1600,100,300,7700,'']},
 stock:{title:'Inventory & Stock Planner',note:'Use one SKU. Count only confirmed incoming units due within the supplier lead time.',labels:['Physical units','Reserved units','Units sold','Days measured','Lead time (days)','Safety days','Review interval (days)','Incoming units','Unit cost'],sample:[20,4,60,30,5,3,7,0,120]}
}
const drafts={}
function planner(k){
 const p=plans[k],stock=k==='stock',a=drafts[k]??=p.sample.slice()
 $('view').innerHTML='<div class="grid"><section class="card"><div class="heading"><h2>'+p.title+'</h2><button id="reset" class="secondary">Reset</button></div><p class="hint">Example values · '+p.note+'</p><div class="fields">'+p.labels.map((l,i)=>{
 const units=stock&&i<8
 return '<label>'+l+'<span class="input">'+(units?'':'₹')+'<input type="number" step="'+(units?1:0.01)+'" min="'+(!stock&&!i?-99999999:stock&&[3,6].includes(i)?1:0)+'" max="99999999" value="'+a[i]+'" '+(!stock&&i===8?'':'required')+'></span></label>'
 }).join('')+'</div><div class="actions"><button id="export" class="btn">Download CSV</button><button class="secondary" id="clear">Clear all</button></div></section><section class="card" aria-live="polite" id="result"></section></div>'
 const fields=[...document.querySelectorAll('.fields input')]
 function refresh(){
  fields.forEach((f,i)=>a[i]=f.value)
  $('export').disabled=true
  try{
   if(fields.some(f=>!f.validity.valid))throw Error('Complete the required fields. Use 0 where no amount applies.')
   const nums=a.map(v=>v===''?null:Number(v))
   let title,value,lines,note
   if(stock){
    const x=replenish(nums)
    title='Suggested reorder'
    value=x.buy+' units'
    lines=[['Free physical units',x.free],['Sales per day',x.rate.toFixed(2)],['Stock cover',x.cover===null?'No sales history':x.cover.toFixed(1)+' days'],['Reorder point',x.trigger+' units'],['Target stock',x.target+' units'],['Purchase cost',money(x.cash)]]
    note=!x.rate?'No observed sales. Check if stockouts hid demand.':(x.short?'Free stock may run out before replenishment. Confirm arrival dates. ':'')+'The estimate covers lead time, safety days and the next review interval. Keep unreceived stock out of your available listing quantity.'
   }else{
    const x=reconcile(nums)
    title=x.expected<0?'Balance shortfall':'Expected payout'
    value=money(Math.abs(x.expected))
    lines=[['Initiated transfer',money(nums[7])],['Transfer minus expected',money(x.gap)],['Bank credit',nums[8]===null?'Unverified':money(nums[8])],['Bank minus transfer',x.bankGap===null?'Unverified':money(x.bankGap)]]
    note=(x.expected<0?'Review the negative balance before expecting a payout. ':x.gap?'Review fees, reserves and adjustments for the transfer difference. ':'Transfer matches the estimate. ')+(x.bankGap===null?'Check your bank statement to confirm receipt.':x.bankGap?'Check the bank reference and payment date.':'Entered bank credit matches the transfer.')+' Payout is cash flow, not profit.'
   }
   $('result').innerHTML='<h2>'+title+'</h2><div class="metric"><span class="value">'+value+'</span></div><div class="line"></div>'+lines.map(([s,v])=>row(s,v)).join('')+'<p class="stats note">'+note+'</p>'
   $('export').disabled=false
   $('export').onclick=()=>download(k,[['Metric','Value'],...p.labels.map((l,i)=>[l,nums[i]??'']),[title,value],...lines])
  }catch(e){$('result').textContent=e.message}
 }
 fields.forEach(f=>f.oninput=refresh)
 $('reset').onclick=()=>{drafts[k]=p.sample.slice();planner(k)}
 $('clear').onclick=()=>{fields.forEach(f=>f.value='');refresh();fields[0].focus()}
 refresh()
}
function inspectCopy(title,bullets,description,terms){
 const b=bullets.split('\n').map(x=>x.trim()).filter(Boolean)
 const all=[title,...b,description].join(' ').toLowerCase()
 const missed=[...new Set(terms.toLowerCase().split(',').map(x=>x.trim()).filter(Boolean))].filter(t=>!all.includes(t))
 const flags=all.match(/\b(?:waterproof|leakproof|guaranteed|best|cures?|100% safe)\b|#1\b/g)||[]
 return [
 ['Title',title.trim()?Array.from(title.trim()).length+' characters. Confirm category limits.':'Add a product title.'],
 ['Bullet points',b.length+' non-empty lines. '+(!b.length?'Add verified features.':new Set(b.map(x=>x.toLowerCase())).size<b.length?'Remove duplicate bullets.':'No exact duplicates.')],
 ['Description',description.trim()?description.trim().split(/\s+/).length+' words.':'Add use, fit and care details.'],
 ['Claims to verify',flags.length?[...new Set(flags)].join(', '):'No matches in the short watchlist.'],
 ['Missing phrases',!terms.trim()?'Add optional phrases to compare.':missed.length?missed.join(', '):'All phrases found.']]
}
const exampleCopy=['10L Insulated Lunch Bag with Front Zip Pocket','One main compartment\nFront pocket for small items','Hand carry bag for packed meals.','insulated lunch bag, office bag']
let copyDraft=exampleCopy.slice()
function quality(){
 $('view').innerHTML='<div class="grid"><section class="card"><div class="heading"><h2>Listing Quality Checker</h2><button id="reset" class="secondary">Example</button></div><p class="hint">Paste public listing text. Results update as you type.</p>'+['Title','Bullet points (one per line)','Description','Optional phrases (comma-separated)'].map((l,i)=>'<label class="note">'+l+'<textarea rows="'+(i===1?4:2)+'" class="copyfield" maxlength="12000"></textarea></label>').join('')+'<div class="actions"><button class="btn" id="export">Download review</button><button class="secondary" id="clear">Clear all</button></div></section><section class="card"><h2>Copy review</h2><div id="findings" aria-live="polite"></div><p class="stats note">These checks use text matching. Verify claims, category rules and measurements yourself. Only add phrases that fit the product.</p></section></div>'
 const fields=[...document.querySelectorAll('.copyfield')]
 function refresh(){
  copyDraft=fields.map(f=>f.value)
  const rows=inspectCopy(...copyDraft)
  $('findings').replaceChildren()
  for(const [name,value] of rows){
   const h=document.createElement('h3'),p=document.createElement('p')
   h.textContent=name;p.textContent=value;$('findings').append(h,p)
  }
  $('export').onclick=()=>download('listing-review',[['Check','Result'],...rows])
 }
 fields.forEach((f,i)=>{f.value=copyDraft[i];f.oninput=refresh})
 $('clear').onclick=()=>{fields.forEach(f=>f.value='');refresh()}
 $('reset').onclick=()=>{copyDraft=exampleCopy.slice();quality()};refresh()
}

function route(){
let k=location.hash.slice(1);if(!Object.hasOwn(tools,k)&&k!=='guide')k='profit'
$('tabs').innerHTML=Object.entries(tools).map(([id,name])=>`<a href="#${id}" class="tab ${id===k?'active':''}" ${id===k?'aria-current="page"':''}>${icon(id)}${name}</a>`).join('')
$('toolsNav').className=k==='guide'?'':'active';$('guideNav').className=k==='guide'?'active':''
discover(k);if(k==='profit'||k==='returns')calculator(k);else if(k==='settlement'||k==='stock')planner(k);else ({ads,research,mcp,guide,quality})[k]()}
document.querySelectorAll('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon))
window.onhashchange=()=>{route();document.getElementById('tabs').scrollIntoView({block:'start'})};route()
