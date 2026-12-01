/* RetailPulse | Order-level summary visualisation from public Olist data. No remote libraries. */
'use strict';
(() => {
const $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const nf = new Intl.NumberFormat('en-US');
const currency = new Intl.NumberFormat('en-US',{maximumFractionDigits:0});
let source, allRows = [], showAll = false;
const fnum = v => nf.format(Math.round(v||0));
const money = v => v == null ? 'N/A' : 'R$' + currency.format(v);
const percent = v => v == null || !Number.isFinite(v) ? 'N/A' : Number(v).toFixed(1)+'%';
const titleMonth = m => m === 'all' ? 'all months' : new Date(`${m}-01T12:00:00Z`).toLocaleDateString('en-GB',{month:'short',year:'numeric',timeZone:'UTC'});
function sumRows(rows) {
  const r = {orders:0,gmv_brl:0,cancelled:0,late:0,eligible_deliveries:0,reviewed:0,weighted_review:0};
  for(const x of rows){
    r.orders+=x.orders||0; r.gmv_brl+=x.gmv_brl||0; r.cancelled+=x.cancelled||0;
    r.late+=x.late||0; r.eligible_deliveries+=x.eligible_deliveries||0;
    r.reviewed+=x.reviewed||0;
    if(x.mean_review!=null)r.weighted_review+=x.mean_review*(x.reviewed||0);
  }
  r.late_rate_pct=r.eligible_deliveries>0?100*r.late/r.eligible_deliveries:null;
  r.cancel_rate_pct=r.orders>0?100*r.cancelled/r.orders:null;
  r.mean_review=r.reviewed>0?r.weighted_review/r.reviewed:null;
  r.average_order=r.orders>0?r.gmv_brl/r.orders:null;
  return r;
}
function svgNode(name,attributes={},text) {
  const e=document.createElementNS(NS,name);
  for(const [k,v] of Object.entries(attributes)) e.setAttribute(k,String(v));
  if(text!==undefined)e.textContent=text;
  return e;
}
function axis(svg,max,w,h,margin,percentage) {
  const iw=w-margin.l-margin.r,ih=h-margin.t-margin.b;
  for(let i=0;i<=4;i++){
    const y=margin.t+ih*i/4;
    svg.appendChild(svgNode('line',{x1:margin.l,y1:y,x2:w-margin.r,y2:y,class:'gridline'}));
    const v=max*(4-i)/4;
    svg.appendChild(svgNode('text',{x:margin.l-9,y:y+5,'text-anchor':'end'},percentage?Math.round(v)+'%':v>=1000?`${(v/1000).toFixed(v%1000===0?0:1)}k`:Math.round(v)));
  }
  return {iw,ih};
}
function emptyChart(svg,label) {
  svg.innerHTML='';svg.setAttribute('viewBox','0 0 620 315');
  svg.appendChild(svgNode('text',{x:310,y:152,'text-anchor':'middle','font-size':17},label));
}
function renderBars(svg,rows){
  if(!rows.length || rows.every(x=>!x.orders)){emptyChart(svg,'No orders in this selection');return;}
  svg.innerHTML='';const w=Math.max(300,Math.round(svg.getBoundingClientRect().width)||620),h=Math.max(240,Math.round(svg.getBoundingClientRect().height)||315),m={l:w<430?46:60,r:14,t:22,b:50};svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
  const max=Math.max(1,Math.max(...rows.map(r=>r.orders)))*1.12;
  const {iw,ih}=axis(svg,max,w,h,m,false);
  const band=iw/rows.length,barWidth=Math.min(42,Math.max(4,band*.62));
  rows.forEach((r,i)=>{
    const x=m.l+i*band+band/2, val=r.orders||0;
    const height=val/max*ih;
    const rect=svgNode('rect',{x:x-barWidth/2,y:m.t+ih-height,width:barWidth,height:Math.max(0,height),rx:Math.min(5,barWidth/4),class:'plot-bar'});
    rect.appendChild(svgNode('title',{},`${titleMonth(r.month)}: ${fnum(val)} orders`));svg.appendChild(rect);
    const interval=Math.max(1,Math.ceil(rows.length/(w<430?5:7)));
    if(i%interval===0||i===rows.length-1){svg.appendChild(svgNode('text',{x,y:h-19,'text-anchor':'middle'},r.month.slice(2).replace('-','/')));}
  });
}
function renderLine(svg,rows){
  if(!rows.length || rows.every(x=>x.late_rate_pct==null)){emptyChart(svg,'No eligible delivered orders for this selection');return;}
  svg.innerHTML='';const w=Math.max(300,Math.round(svg.getBoundingClientRect().width)||620),h=Math.max(240,Math.round(svg.getBoundingClientRect().height)||315),m={l:w<430?46:61,r:14,t:22,b:50};svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
  const values=rows.filter(x=>x.late_rate_pct!==null).map(r=>r.late_rate_pct);
  const max=Math.min(100,Math.max(5,Math.ceil(Math.max(...values)*1.15/5)*5));const {iw,ih}=axis(svg,max,w,h,m,true);
  const xAt=i=>m.l+(rows.length===1?iw/2:i*iw/(rows.length-1));
  const yAt=r=>m.t+ih-r.late_rate_pct/max*ih;
  let segment=[];
  function flush(){if(segment.length>1)svg.appendChild(svgNode('polyline',{points:segment.map(p=>p.join(',')).join(' '),class:'plot-line'}));segment=[];}
  rows.forEach((r,i)=>{
    if(r.late_rate_pct==null){flush();return;}
    segment.push([xAt(i),yAt(r)]);
  });flush();
  rows.forEach((r,i)=>{
    if(r.late_rate_pct==null)return;
    const x=xAt(i),y=yAt(r);
    const c=svgNode('circle',{cx:x,cy:y,r:rows.length===1?7:4,class:'plot-point'});
    c.appendChild(svgNode('title',{},`${titleMonth(r.month)}: ${percent(r.late_rate_pct)} late • ${fnum(r.late)} / ${fnum(r.eligible_deliveries)} eligible`));svg.appendChild(c);
  });
  const interval=Math.max(1,Math.ceil(rows.length/(w<430?5:7)));
  rows.forEach((r,i)=>{if(i%interval===0||i===rows.length-1)svg.appendChild(svgNode('text',{x:xAt(i),y:h-19,'text-anchor':'middle'},r.month.slice(2).replace('-','/')));});
}
function monthSeries(month,state){
  const periods=(month==='all'?source.monthly.map(x=>x.month):[month]);
  return periods.map(m=>({month:m,...sumRows(allRows.filter(r=>r.month===m&&(state==='all'||r.state===state)))}));
}
function rankedStates(month){
  const included=allRows.filter(r=>month==='all'||r.month===month);
  return source.states.map(s=>({state:s.state,...sumRows(included.filter(r=>r.state===s.state))})).filter(x=>x.orders>0);
}
function renderStates(month,state){
  const ranking=$('ranking').value;
  const rows=rankedStates(month);
  if(ranking==='rate'){
    rows.sort((a,b)=> (b.eligible_deliveries>=50?b.late_rate_pct:-1)-(a.eligible_deliveries>=50?a.late_rate_pct:-1)||b.eligible_deliveries-a.eligible_deliveries);
  }else rows.sort((a,b)=>b.late-a.late);
  const visible=showAll?rows:rows.slice(0,8);
  const tbody=$('stateRows');tbody.replaceChildren();
  const max=Math.max(1,...rows.map(x=>x.late_rate_pct||0));
  for(const r of visible){
    const tr=document.createElement('tr');if(r.state===state)tr.className='selected-row';
    const vals=[r.state,fnum(r.orders),fnum(r.eligible_deliveries),fnum(r.late)];
    for(const v of vals){const td=document.createElement('td');td.textContent=v;tr.appendChild(td);}
    const td=document.createElement('td');td.className='rate-cell';
    td.append(document.createTextNode(percent(r.late_rate_pct)));
    const track=document.createElement('span');track.className='rate-track';track.setAttribute('aria-hidden','true');
    const fill=document.createElement('span');fill.className='rate-fill';fill.style.width=`${Math.round(100*(r.late_rate_pct||0)/max)}%`;
    track.appendChild(fill);td.appendChild(track);tr.appendChild(td);tbody.appendChild(tr);
  }
  $('tableCount').textContent=`Showing ${visible.length} of ${rows.length} states${state!=='all'?' • highlighted: '+state:''}`;
  $('showMore').hidden=rows.length<=8;$('showMore').textContent=showAll?'Show fewer states':'Show all states';
  $('regionSub').textContent=ranking==='rate'?'Ranked by late rate (states with ≥50 eligible deliveries prioritized)':'Ranked by number of late deliveries';
  return rows;
}
function renderInsights(month,state,selection,states){
 const base=sumRows(allRows.filter(r=>month==='all'||r.month===month));
 let html='';
 if(selection.orders===0){$('insightTitle').textContent='No matching records';$('insight').textContent='Try resetting the filters to view another purchase cohort or state.';return;}
 if(state==='all'){
  $('insightTitle').textContent='Volume and risk are different';
  const volume=states.reduce((a,b)=>b.late>a.late?b:a,states[0]);
  const risk=states.filter(x=>x.eligible_deliveries>=50).sort((a,b)=>b.late_rate_pct-a.late_rate_pct)[0];
  html=`<p><strong>${volume.state}</strong> contributes the most late deliveries (${fnum(volume.late)}), partly reflecting its order volume.</p>`;
  if(risk)html+=`<p><strong>${risk.state}</strong> has the highest observed late rate among states with at least 50 eligible deliveries (${percent(risk.late_rate_pct)}; n=${fnum(risk.eligible_deliveries)}).</p>`;
 }else{
  $('insightTitle').textContent='Compare this state with its peers';
  html=`<p><strong>${state}</strong> has ${fnum(selection.late)} late deliveries out of ${fnum(selection.eligible_deliveries)} eligible deliveries (${percent(selection.late_rate_pct)}).</p><p>All-state benchmark for ${month==='all'?'all available months':titleMonth(month)}: <strong>${percent(base.late_rate_pct)}</strong> across ${fnum(base.eligible_deliveries)} eligible deliveries.</p>`;
 }
 $('insight').innerHTML=html;
}
function chooseFocus(month,state){
 if(month!=='all')return month;
 if(state==='all' && source.investigation?.cohort?.month)return source.investigation.cohort.month;
 const ms=monthSeries('all',state);
 const eligible=ms.filter(x=>x.eligible_deliveries>=50);
 const candidates=eligible.length?eligible:ms.filter(x=>x.eligible_deliveries>0);
 return candidates.sort((a,b)=>(b.late_rate_pct??-1)-(a.late_rate_pct??-1))[0]?.month||null;
}
function renderInvestigation(month,state){
 const focus=chooseFocus(month,state), scope=state==='all'?'All states':state;
 $('caseScope').textContent=scope;
 $('heroEyebrow').textContent=month==='all'?'FEATURED INVESTIGATION':'SELECTED PURCHASE COHORT';
 $('caseLabel').textContent=month==='all'?'Highest observed qualifying cohort':'Selected purchase cohort';
 if(!focus){for(const id of ['caseMonth','caseRate','caseLate','heroMonth','heroRate'])$(id).textContent='N/A';$('heroDetail').textContent='No eligible deliveries for this selection.';$('caseComparison').textContent='No eligible deliveries for comparison.';$('caseStates').textContent='Not enough data in this selection.';return;}
 const rows=monthSeries('all',state),index=rows.findIndex(r=>r.month===focus),r=rows[index];
 $('caseMonth').textContent=titleMonth(focus);$('caseRate').textContent=percent(r.late_rate_pct);$('caseLate').textContent=fnum(r.late);$('heroMonth').textContent=titleMonth(focus)+(state==='all'?'':' · '+state);$('heroRate').textContent=percent(r.late_rate_pct);$('heroDetail').textContent=`${fnum(r.late)} of ${fnum(r.eligible_deliveries)} eligible deliveries arrived late in this purchase cohort.`;$('caseEligible').textContent=`of ${fnum(r.eligible_deliveries)} eligible deliveries`;
 $('caseRateNote').textContent=r.eligible_deliveries<50?'Small cohort — interpret carefully':'Delivered orders with valid ETA';
 const prior=rows[index-1],next=rows[index+1];
 const part=v=>v?`${titleMonth(v.month)}: ${percent(v.late_rate_pct)} (n=${fnum(v.eligible_deliveries)})`:'outside data range';
 $('caseComparison').textContent=`${titleMonth(focus)}: ${percent(r.late_rate_pct)} (${fnum(r.late)} of ${fnum(r.eligible_deliveries)}). Prior: ${part(prior)}. Next: ${part(next)}. These are purchase-month cohorts, not delivery-calendar months.`;
 if(state==='all'){
  const states=rankedStates(focus).sort((a,b)=>b.late-a.late).slice(0,3);
  $('caseStates').textContent=states.length?`Largest late-delivery counts: ${states.map(x=>`${x.state} — ${fnum(x.late)} late; ${percent(x.late_rate_pct)} of ${fnum(x.eligible_deliveries)} eligible`).join(' · ')}.`:'No state breakdown is available.';
 }else{
  const national=sumRows(allRows.filter(x=>x.month===focus));
  $('caseStates').textContent=`${state} represents ${fnum(r.late)} of ${fnum(national.late)} late deliveries across all states in ${titleMonth(focus)}. State late rate: ${percent(r.late_rate_pct)}; all-state late rate: ${percent(national.late_rate_pct)}.`;
 }
 $('caseContext').textContent=month==='all'?`Focus: ${titleMonth(focus)} in ${scope}. This cohort was selected for its late rate${state==='all'?' among months with at least 500 eligible deliveries':''}; change the filters to investigate other cohorts.`:`Focus: the selected ${titleMonth(focus)} purchase cohort in ${scope}; adjacent cohorts provide historical context.`;
}
function render(){
 const month=$('month').value,state=$('state').value;
 const rows=allRows.filter(r=>(month==='all'||r.month===month)&&(state==='all'||r.state===state));
 const a=sumRows(rows);
 $('orders').textContent=fnum(a.orders);$('gmv').textContent=money(a.gmv_brl);$('late').textContent=percent(a.late_rate_pct);$('cancel').textContent=percent(a.cancel_rate_pct);
 $('lateDenom').textContent=`${fnum(a.late)} of ${fnum(a.eligible_deliveries)} eligible deliveries`;
 $('cancelDenom').textContent=`${fnum(a.cancelled)} of ${fnum(a.orders)} purchased orders`;
 $('averageOrder').textContent=money(a.average_order);$('review').textContent=a.mean_review==null?'N/A':`${a.mean_review.toFixed(2)} / 5`;
 $('eligible').textContent=fnum(a.eligible_deliveries);$('reviewed').textContent=fnum(a.reviewed);
 $('scope').textContent=`Showing ${fnum(a.orders)} unique orders • ${month==='all'?'all available months':titleMonth(month)} • ${state==='all'?'all 27 states':state}`;
 const series=monthSeries(month,state);renderBars($('ordersChart'),series);renderLine($('lateChart'),series);
 $('ordersChartDescription').textContent=series.length===1?`${titleMonth(series[0].month)}: ${fnum(series[0].orders)} purchased orders.`:`${series.length} purchase months shown. Select a month to examine a specific cohort.`;
 $('lateChartDescription').textContent=series.length===1?`Late rate: ${percent(series[0].late_rate_pct)} across ${fnum(series[0].eligible_deliveries)} eligible deliveries.`:'Months without qualifying deliveries are shown as gaps, not 0%.';
 const states=renderStates(month,state);renderInsights(month,state,a,states);renderInvestigation(month,state);
}
function exportCSV(){
 if(!source)return;
 const month=$('month').value,state=$('state').value;
 const rows=allRows.filter(r=>(month==='all'||r.month===month)&&(state==='all'||r.state===state));
 const cols=['month','state','orders','gmv_brl','cancelled','eligible_deliveries','late','late_rate_pct','cancel_rate_pct','reviewed','mean_review'];
 const esc=v=>`"${String(v??'').replace(/"/g,'""')}"`;
 const csv=[cols.join(','),...rows.map(r=>cols.map(c=>esc(r[c])).join(','))].join('\r\n');
 const blob=new Blob([csv],{type:'text/csv;charset=utf-8;'}),url=URL.createObjectURL(blob),a=document.createElement('a');
 a.href=url;a.download=`retailpulse_${month}_${state}_cohorts.csv`;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),500);
}
async function boot(){
 try{
  const embedded=$('embedded-data');
  if(embedded){source=JSON.parse(embedded.textContent);}
  else{
    const response=await fetch('./summary.json',{cache:'no-cache'});
    if(!response.ok)throw Error(`summary.json returned HTTP ${response.status}`);
    source=await response.json();
  }
  if(!Array.isArray(source.segments)||!Array.isArray(source.monthly)||!Array.isArray(source.states))throw Error('Data summary missing required aggregations');
  allRows=source.segments;
  // Check the displayed grand total against the source's order-level reconciliation.
  const totals=sumRows(allRows);
  if(totals.orders!==source.quality.valid_orders)throw Error(`Order totals do not reconcile (${totals.orders} vs ${source.quality.valid_orders})`);
  for(const m of source.monthly){const opt=new Option(titleMonth(m.month),m.month);$('month').appendChild(opt);}
  for(const s of source.states){const opt=new Option(s.state,s.state);$('state').appendChild(opt);}
  $('month').addEventListener('change',render);$('state').addEventListener('change',render);
  $('ranking').addEventListener('change',()=>{showAll=false;render();});
  $('reset').addEventListener('click',()=>{$('month').value='all';$('state').value='all';$('ranking').value='volume';showAll=false;render();});
  $('showMore').addEventListener('click',()=>{showAll=!showAll;render();});
  $('export').addEventListener('click',exportCSV);
  let resizeHandle;window.addEventListener('resize',()=>{clearTimeout(resizeHandle);resizeHandle=setTimeout(render,120);});
  $('period').textContent=`${source.period.first} through ${source.period.last}`;
  render();
 }catch(error){console.error('RetailPulse initialization error:',error);$('errorBanner').hidden=false;$('errorBanner').textContent=`Dashboard data could not be loaded: ${error.message}. Please check that summary.json is present alongside index.html.`;$('scope').textContent='Data unavailable';}
}
boot();
})();