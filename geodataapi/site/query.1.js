'use strict';
const $ = id => document.getElementById(id);
const sw = {
  dataQuery:'Utafutaji wa maeneo', viewPanels:'Chagua sehemu ya kuonyesha', hierarchy:'Mpangilio wa maeneo', apiUrl:'URL ya ombi la GET', apiJson:'Jibu la JSON', scope:'Zanzibar pekee. Data mpya za Bara hazijachapishwa hapa.',
  skip:'Ruka hadi kwenye utafutaji', title:'Hoji data za maeneo', sources:'Vyanzo', search:'Jina au msimbo', example:'Mfano: Kilimahewa', archiveExample:'Mfano: Arusha', zanzibarLabel:'Zanzibar 2025',
  level:'Ngazi', dataset:'Seti ya data', apply:'Tafuta', reset:'Ondoa vichujio', results:'Matokeo', api:'API', name:'Jina',
  type:'Aina', parent:'Eneo mama', id:'Msimbo', previous:'Nyuma', next:'Mbele', open:'Fungua JSON', copyUrl:'Nakili URL',
  copyCurl:'Nakili cURL', copyJson:'Nakili JSON', response:'Jibu', dataFile:'Chanzo cha data', crosscheck:'Orodha ya serikali ya Zanzibar', sourceJson:'Vyanzo (JSON)',
  html:'Pakua kichagua eneo cha HTML (API v2)', reference:'Rejea rasmi', all:'Ngazi zote', region:'Mkoa', district:'Wilaya',
  council:'Halmashauri', ward:'Kata', wadi:'Wadi ya uchaguzi', ward_shehia:'Kata / shehia', 'ward-area':'Kata / shehia', shehia:'Shehia', locality:'Kijiji / mtaa',
  village:'Kijiji', mtaa:'Mtaa', start:'Tanzania', loading:'Inapakia…', noRows:'Hakuna matokeo kwa vichujio hivi.',
  notPublished:'Ngazi hii haipatikani katika seti hii ya data.', ambiguous:'Kuna rekodi zinazofanana. Uhusiano wake haujathibitishwa.',
  missing:'Hakuna rekodi zilizounganishwa na eneo hili katika seti hii.', notFound:'Eneo au seti ya data haipo. Ondoa vichujio uanze upya.',
  failed:'Ombi limeshindwa. Angalia muunganisho kisha ujaribu tena.', copied:'Imenakiliwa.', copyError:'Haikunakiliwa.',
  disputed:'Wete na Micheweni hazijaunganishwa hapa. Rekodi za mradi zinapingana na ripoti rasmi kuhusu mkoa wake.',
  historical:'Rekodi za kihistoria; si rejista rasmi ya sasa. Tarehe ya ukusanyaji haijathibitishwa.',
  electoral:'Orodha ya uchaguzi wa Zanzibar, si rejista ya sasa ya utawala wa Tanzania.',
  effective:'Tarehe ya data', sourceDate:'Tarehe ya kuchapishwa', partial:'Ina sehemu ya maeneo', readOnly:'Ombi la kusoma data',
};
const en = {
  dataQuery:'Location query', viewPanels:'Select view', hierarchy:'Place hierarchy', apiUrl:'API GET URL', apiJson:'API JSON response', scope:'Zanzibar only. New Mainland records are not published here.',
  skip:'Skip to search', title:'Query Tanzania locations', sources:'Sources', search:'Name or ID', example:'Example: Kilimahewa', archiveExample:'Example: Arusha', zanzibarLabel:'Zanzibar 2025',
  level:'Level', dataset:'Dataset', apply:'Search', reset:'Clear filters', results:'Results', api:'API', name:'Name',
  type:'Type', parent:'Parent', id:'ID', previous:'Back', next:'Next', open:'Open JSON', copyUrl:'Copy URL',
  copyCurl:'Copy cURL', copyJson:'Copy JSON', response:'Response', dataFile:'Data source', crosscheck:'Zanzibar government reference chart', sourceJson:'Sources (JSON)',
  html:'Download the HTML picker (API v2)', reference:'Official reference', all:'All levels', region:'Region', district:'District',
  council:'Council', ward:'Ward', wadi:'Electoral wadi', ward_shehia:'Ward / shehia', 'ward-area':'Ward / shehia', shehia:'Shehia', locality:'Village / mtaa',
  village:'Village', mtaa:'Mtaa', start:'Tanzania', loading:'Loading…', noRows:'No results match these filters.',
  notPublished:'This level is not published in the selected dataset.', ambiguous:'Some labels match more than one record. The relationship is not verified.',
  missing:'No rows are linked to this place in the selected dataset.', notFound:'This place or source is not available. Clear filters to start again.',
  failed:'Request failed. Check your connection and retry.', copied:'Copied.', copyError:'Could not copy.',
  disputed:'Wete and Micheweni are not linked here. Project records and the official report disagree about the parent region.',
  historical:'Historical project records, not a current official register. Collection date is unverified.',
  electoral:'Zanzibar electoral list, not a current nationwide administrative register.',
  effective:'Data effective date', sourceDate:'Published', partial:'Partial geographic coverage', readOnly:'Read-only request',
};
const kinds = ['', 'region','district','council','ward-area','wadi','shehia','locality','village','mtaa'];
const fields = ['source','parent','type','q','cursor','record'];
const empty = {source:'zanzibar-election-2025',parent:'',type:'',q:'',cursor:'',record:''};
const API = '/api/v3/places/';
const refs = '/api/v3/sources/';
let locale='sw', sources=[], sourceLinks=[], data=null, reply=null, code=null, pending=false, error='', task=null, message='';
try { if (window.localStorage.getItem('tzgeo:lang')==='en') locale='en'; } catch {}
const t = key => (locale === 'sw' ? sw : en)[key] || key;
function initial() {
  const incoming = new URLSearchParams(window.location.search);
  const next = {...empty};
  fields.forEach(k => { if(incoming.get(k)) next[k]=incoming.get(k); });
  // Only explicit archive URLs may use archived region, district and ward links.
  if (next.source==='legacy' && !next.parent && incoming.get('region')) {
    const region=incoming.get('region'),district=incoming.get('district');
    if (/^[a-z0-9-]+$/.test(region)) next.parent='r:'+region;
    if (next.parent && /^[a-z0-9-]+$/.test(district||'')) next.parent='d:'+region+':'+district;
    if (next.parent && incoming.get('ward')) next.q=incoming.get('ward').slice(0,80);
  }
  return next;
}
let state=initial(), endpoint=requestPath(state);
function urlFor(s) {
  const out = new URL('/explore/',window.location.origin);
  for (const key of fields) if (s[key]!==empty[key]) out.searchParams.set(key,s[key]);
  return out;
}
function requestPath(s) {
  const query = new URLSearchParams({source:s.source});
  if (!s.record) ['parent','type','q','cursor'].forEach(k=>{if(s[k])query.set(k,s[k]);});
  return API+(s.record?encodeURIComponent(s.record)+'/':'')+'?'+query;
}
function selectedSource() { return sources.find(s => s.id===state.source); }
function sourceOptions() {
  const labels = kinds.map(v=>new Option(t(v||'all'),v));
  $('kind').replaceChildren(...labels);
  if (state.type && !kinds.includes(state.type)) $('kind').append(new Option(t(state.type),state.type));
  $('kind').value=state.type;
  if (!sources.length) {
    $('dataset').replaceChildren(new Option(t('loading'),state.source)); $('dataset').disabled=true;
  } else {
    $('dataset').replaceChildren(...sources.map(s=>new Option(s.id===empty.source?t('zanzibarLabel'):s.title[locale],s.id)));
    if (!selectedSource()) $('dataset').append(new Option(state.source,state.source));
    $('dataset').disabled=false; $('dataset').value=state.source;
  }
}
function showSource() {
  const current=selectedSource();
  $('scope-line').hidden=state.source!==empty.source;
  $('source-badge').textContent=current?current.title[locale]+(current.effectiveDate?' · '+current.effectiveDate:current.published?' · '+current.published:''):'';
  $('source-status').textContent=current?t(current.status==='historical'||current.status==='electoral'?current.status:'partial'):'';
  $('source-version').textContent=current?[current.version,current.effectiveDate?t('effective')+' '+current.effectiveDate:'',current.published?t('sourceDate')+' '+current.published:'',current.counts?Object.entries(current.counts).map(([key,count])=>count+' '+t(key)).join(', '):'',current.license||''].filter(Boolean).join(' · '):'';
  $('source-origin').href=current?.sourceUrl||refs;
  $('source-crosscheck').hidden=!current?.corroborationUrl;
  $('source-crosscheck').href=current?.corroborationUrl||refs;
  $('references').replaceChildren(...sourceLinks.map(ref=>{
    const link=document.createElement('a');link.href=ref.url;link.textContent=ref.name;return link;
  }));
}
function drawTrail() {
  const path=data?.path||[];
  const bar=$('trail');
  if (!path.length&&!state.parent) {bar.hidden=true;return;}
  bar.hidden=false;
  bar.replaceChildren();
  for (const p of [{id:'',name:t('start')},...path]) {
    const b=document.createElement('button');b.type='button';b.textContent=p.name;
    if (state.parent===p.id) b.setAttribute('aria-current','location');
    b.addEventListener('click',()=>go({...state,parent:p.id,type:'',q:'',cursor:'',record:''}));
    if (bar.childElementCount) {const s=document.createElement('span');s.textContent='›';s.setAttribute('aria-hidden','true');bar.append(s);}
    bar.append(b);
  }
}
function showApi(which) {
  const mobile=which==='api';
  document.querySelector('.work').classList.toggle('show-api',mobile);
  for (const [id,status] of [['api-tab',mobile],['table-tab',!mobile]]) {
    $(id).classList.toggle('active',status);$(id).setAttribute('aria-pressed',String(status));
  }
}
function drawRows() {
  const tbody=$('rows');tbody.replaceChildren();
  for (const row of (data?.places||[])) {
    const tr=document.createElement('tr');
    const content=[row.name,t(row.type),row.parentName||'–',row.id];
    content.forEach((value,i)=>{
      const td=document.createElement('td');
      if(i!==0)td.textContent=value;
      else {
        const b=document.createElement('button');b.type='button';b.textContent=value;b.className='row-action';
        if(row.hasChildren||row.type==='region'||row.type==='district'||row.type==='council') {
          const hint=document.createElement('span');hint.textContent='›';hint.setAttribute('aria-hidden','true');b.append(hint);
          b.addEventListener('click',()=>go({source:state.source,parent:row.id,type:'',q:'',cursor:'',record:''}));
        } else b.addEventListener('click',()=>{go({...state,record:row.id});showApi('api');});
        td.append(b);
      }
      tr.append(td);
    });
    tbody.append(tr);
  }
  const moved=data?.total?data.offset+data.places.length:0;
  $('count').textContent=data?.total ? (data.offset+1)+'–'+moved+' / '+data.total : data?'0':'';
  $('previous').disabled=!data?.previous||pending;
  $('next').disabled=!data?.next||pending;
  const keys = {not_published:'notPublished',ambiguous:'ambiguous',missing:'missing',pemba_parent_dispute:'missing'};
  const status=pending&&!data?'loading':error||(!data?.places.length&&data?(keys[data.coverage]||'noRows'):'');
  $('state').textContent=status?t(status):'';
  $('table-wrap').hidden=!data?.places.length;
  const notice=data?.notice||reply?.notice;
  $('notice').hidden=!notice;
  if(notice){
    $('notice-text').textContent=t('disputed');$('notice-link').href=notice.sourceUrl;
  }
  drawTrail();
}
function draw() {
  document.documentElement.lang=locale;
  document.title='Tanzania Geo-Data · '+t('title');
  document.querySelectorAll('[data-t]').forEach(el=>{el.textContent=t(el.dataset.t);});
  document.querySelectorAll('[data-label]').forEach(el=>{el.setAttribute('aria-label',t(el.dataset.label));});
  document.querySelectorAll('[data-placeholder]').forEach(el=>{el.placeholder=t(el.dataset.placeholder);});
  $('search').placeholder=t(state.source==='legacy'?'archiveExample':'example');
  $('language').textContent=locale==='sw'?'English':'Kiswahili';$('language').lang=locale==='sw'?'en':'sw';
  $('endpoint').value=window.location.origin+endpoint;
  $('open-json').href=endpoint;
  $('response-code').textContent=pending?'…':code||'–';
  $('response-code').dataset.error=code>=400?'1':'0';
  $('copy-json').disabled=!reply||pending;
  $('response').textContent=reply?JSON.stringify(reply,null,2):'';
  $('copy-note').textContent=message?t(message):'';
  showSource(); drawRows();
}
async function send(path, signal) {
  const r=await fetch(path,{signal,headers:{Accept:'application/json'}});
  return {status:r.status,body:await r.json()};
}
let first=true;
async function go(next, historyMode='push') {
  task?.abort();
  const active=new AbortController();
  task=active;
  const keepData=Boolean(next.record&&data&&state.parent===next.parent&&state.source===next.source);
  state=next;
  if(historyMode==='push')window.history.pushState(null,'',urlFor(next));
  $('search').value=state.q;
  sourceOptions();
  if(!keepData)data=null;
  pending=true;error='';message='';reply=null;code=null;endpoint=requestPath(next);draw();
  const base={...next,record:''};
  try {
    const result=await send(endpoint,active.signal);
    if(active.signal.aborted)return;
    if(!keepData&&next.record) {
      const list=await send(requestPath(base),active.signal);
      if(active.signal.aborted)return;
      if(list.status===200)data=list.body;
    }
    code=result.status;reply=result.body;
    if(result.status===200&&!next.record)data=result.body;
    else if(result.status!==200)error=result.status===404?'notFound':'failed';
  } catch(e) {
    if(active.signal.aborted)return;
    error='failed';
  }
  pending=false;draw();
  if(first){
    first=false;
    if(next.record)showApi('api');
  }
}
async function copy(text) {
  try { await navigator.clipboard.writeText(text);message='copied'; }
  catch { message='copyError'; }
  $('copy-note').textContent=t(message);
}
$('filters').addEventListener('submit',e=>{
  e.preventDefault();
  go({...state,source:$('dataset').value||state.source,type:$('kind').value,q:$('search').value.trim(),cursor:'',record:''});
});
$('kind').addEventListener('change',()=>go({...state,type:$('kind').value,q:$('search').value.trim(),cursor:'',record:''}));
$('dataset').addEventListener('change',()=>go({...empty,source:$('dataset').value}));
$('reset').addEventListener('click',()=>go({...empty,source:state.source}));
$('previous').addEventListener('click',()=>data?.previous&&go({...state,cursor:data.previous,record:''}));
$('next').addEventListener('click',()=>data?.next&&go({...state,cursor:data.next,record:''}));
$('table-tab').addEventListener('click',()=>showApi('table'));
$('api-tab').addEventListener('click',()=>showApi('api'));
$('language').addEventListener('click',()=>{
  locale=locale==='sw'?'en':'sw';
  try{window.localStorage.setItem('tzgeo:lang',locale);}catch{}
  sourceOptions();draw();
});
$('copy-url').addEventListener('click',()=>copy($('endpoint').value));
$('copy-curl').addEventListener('click',()=>copy("curl -fsS '"+$('endpoint').value+"'"));
$('copy-json').addEventListener('click',()=>reply&&copy(JSON.stringify(reply,null,2)));
$('sources-open').addEventListener('click',()=>{ $('source-panel').open=true; $('source-panel').scrollIntoView({block:'nearest'});$('source-panel').querySelector('summary').focus(); });
$('source-badge').addEventListener('click',()=>{$('source-panel').open=true;});
window.addEventListener('popstate',()=>go(initial(),'keep'));
send(refs).then(({body,status})=>{
  if(status!==200)return;
  sources=body.sources;sourceLinks=body.referenceLinks;sourceOptions();draw();
}).catch(()=>{});
go(state,'keep');
