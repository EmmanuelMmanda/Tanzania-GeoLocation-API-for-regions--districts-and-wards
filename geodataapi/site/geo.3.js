'use strict';
const $ = id => document.getElementById(id);
const sw = {
  skip:'Ruka hadi kwenye utafutaji', browse:'Tafuta eneo', developers:'Kwa watengenezaji',
  kicker:'MWONGOZO WA MAENEO', headline:'Tafuta eneo nchini Tanzania',
  lede:'Anza na mkoa, chagua wilaya, kisha angalia kata zinazopatikana kwenye orodha hii.',
  select:'Chagua eneo',
  region:'Mkoa', district:'Wilaya', ward:'Kata', wardZanzibar:'Kata / shehia', retry:'Jaribu tena',
  coverage:'Wete na Micheweni hazijaunganishwa hapa. Rekodi ya mradi inapingana na ripoti rasmi kuhusu mkoa wake.', coverageReference:'Angalia ripoti rasmi',
  selection:'Eneo ulilochagua', noSelection:'Hakuna eneo lililochaguliwa.', go:'Chagua mkoa ili kuanza.',
  copyLink:'Nakili kiungo cha eneo', aboutData:'Kuhusu orodha hii',
  sourceDesc:'Hizi ni rekodi za mradi za Aprili 2023, si rejista rasmi ya sasa. Tarehe ya ukusanyaji haijathibitishwa. Hakuna ramani za mipaka au anwani kamili.',
  sourceCare:'Kata zisizo na uhusiano wazi hazijaunganishwa kwa kukisia. Tumia taarifa rasmi kwa maamuzi yanayohitaji majina ya sasa.',
  source:'Rekodi za mradi', nbs:'Ripoti rasmi za NBS (2022)',
  apiHelp:'Fungua ombi la API, nakili mfano, au tumia kichagua eneo kwenye fomu yako.',
  currentRequest:'Ombi la API', copyCurl:'Nakili curl', openJson:'Fungua JSON',
  component:'Kichagua eneo kinachoweza kutumika tena', componentHelp:'Mfano wa HTML na JavaScript kwa fomu za usajili, maeneo ya huduma na uwasilishaji.',
  download:'Pakua mfano wa HTML', copyHtml:'Nakili HTML',
  apiNote:'API v1 bado ipo kwa programu zilizoiunganisha. Kwa kazi mpya, tumia API v2 inayotambua mkoa na wilaya kwa pamoja.',
  dataVersion:'Toleo na chanzo cha data',
  loading:'Inapakia…', chooseRegion:'Chagua mkoa', chooseDistrict:'Chagua wilaya',
  chooseWard:'Chagua kata', waitingDistrict:'Chagua mkoa kwanza', waitingWard:'Chagua wilaya kwanza',
  readyDistrict:'Chagua wilaya ili kuona kata zake.', readyWard:'Chagua kata au nakili kiungo cha wilaya.',
  resolved:'Unaweza kunakili kiungo cha eneo hili.', missing:'Orodha hii haina kata zilizounganishwa na wilaya hii.',
  ambiguous:'Wilaya ina rekodi zaidi ya moja zenye jina hili. Kata hazijaunganishwa kwa kukisia.',
  noDistrict:'Hakuna wilaya zilizoorodheshwa kwa mkoa huu.', noWard:'Hakuna kata zilizoorodheshwa kwa wilaya hii.',
  failure:'Hatukuweza kupakia orodha. Angalia muunganisho, kisha jaribu tena.',
  unavailable:'Baadhi ya chaguo katika kiungo hayapatikani kwenye toleo hili. Chagua eneo jipya.',
  copied:'Imenakiliwa.', copyError:'Haikunakiliwa. Fungua kiungo au nakili maandishi mwenyewe.',
  counts:c => c.regionRows+' mikoa · rekodi '+c.districtRows+' za wilaya · rekodi '+c.wardRows+' za kata',
};
const en = {
  skip:'Skip to the location picker', browse:'Find a place', developers:'For developers',
  kicker:'TANZANIA LOCATION DIRECTORY', headline:'Find a place in Tanzania.',
  lede:'Start with a region, choose a district, then see the wards available in this directory.',
  select:'Choose a place',
  region:'Region', district:'District', ward:'Ward', wardZanzibar:'Ward / shehia', retry:'Retry',
  coverage:'Wete and Micheweni are not linked here. The project records and the official report disagree about their parent region.', coverageReference:'See the official report',
  selection:'Selected place', noSelection:'No place selected.', go:'Choose a region to begin.',
  copyLink:'Copy location link', aboutData:'About this directory',
  sourceDesc:'These are project records from April 2023, not an official current register. The date of collection is unverified. The API has no boundaries or street addresses.',
  sourceCare:'Wards without an unambiguous relationship are not guessed. Check official sources when current administrative names matter.',
  source:'Project records', nbs:'Official NBS reports (2022)',
  apiHelp:'Open the API request, copy an example, or use the location picker in your own form.',
  currentRequest:'API request', copyCurl:'Copy curl', openJson:'Open JSON',
  component:'Reusable location picker', componentHelp:'An HTML and JavaScript example for sign-up forms, service areas, and deliveries.',
  download:'Download HTML example', copyHtml:'Copy HTML',
  apiNote:'Existing apps can keep using API v1. For new integrations, API v2 scopes districts and wards to their parents.',
  dataVersion:'Data version and source',
  loading:'Loading…', chooseRegion:'Choose a region', chooseDistrict:'Choose a district',
  chooseWard:'Choose a ward', waitingDistrict:'Choose a region first', waitingWard:'Choose a district first',
  readyDistrict:'Choose a district to see its wards.', readyWard:'Choose a ward or copy the district link.',
  resolved:'You can copy a link to this location.', missing:'This directory has no wards linked to this district.',
  ambiguous:'More than one district record uses this name. No ward relationship has been guessed.',
  noDistrict:'No districts are listed for this region.', noWard:'No wards are listed for this district.',
  failure:'The list could not load. Check your connection and retry.',
  unavailable:'Some choices in this link are not available in this data version. Choose a new location.',
  copied:'Copied.', copyError:'Could not copy. Open the link or copy the text manually.',
  counts:c => c.regionRows+' regions · '+c.districtRows+' district records · '+c.wardRows+' ward records',
};
const root = '/api/v2/';
const nodes = ['region', 'district', 'ward'].map($);
const options = [[], [], []];
const selected = ['', '', ''];
const placeholders = ['chooseRegion', 'chooseDistrict', 'chooseWard'];
const waiting = ['loading', 'waitingDistrict', 'waitingWard'];
let lang = 'sw';
let loading = -1, status = '', detail = 'go', data = null, coverage = null, metadata = null, current = root+'regions/';
let controller = null, retryAction = null, clickNote = '', noteTimer = null;
try { if (localStorage.getItem('tzgeo:lang') === 'en') lang = 'en'; } catch {}
const t = key => (lang === 'en' ? en : sw)[key];
const apiURL = () => window.location.origin + current;
const wanted = () => ['region', 'district', 'ward'].map(k => new URLSearchParams(window.location.search).get(k) || '');
function requestPath(index) {
  if (index === 0) return root+'regions/';
  const region = encodeURIComponent(selected[0]);
  if (index === 1) return root+'regions/'+region+'/districts/';
  return root+'regions/'+region+'/districts/'+encodeURIComponent(selected[1])+'/wards/';
}
function resultLink() {
  const url = new URL('/explore/', window.location.origin);
  selected.forEach((value, index) => { if (value) url.searchParams.set(nodes[index].id, value); });
  return url;
}
function emit() {
  document.documentElement.lang = lang;
  document.title = 'Tanzania Geo-Data · '+t('browse');
  $('language').textContent = lang === 'en' ? 'Kiswahili' : 'English';
  $('language').lang = lang === 'en' ? 'sw' : 'en';
  document.querySelectorAll('[data-t]').forEach(el => {
    const word = el.dataset.t === 'ward' && /^(unguja|pemba)-/.test(selected[0]) ? 'wardZanzibar' : el.dataset.t;
    el.textContent = t(word);
  });
  $('coverage-notice').hidden = !coverage;
  if (coverage) {
    $('coverage-text').textContent = t('coverage');
    $('coverage-source').href = coverage.sourceUrl;
  }
  nodes.forEach((field,index) => {
    const label = index === loading ? 'loading' : options[index].length ? placeholders[index] : waiting[index];
    const next = [new Option(t(label), ''), ...options[index].map(x => new Option(x.name, x.id))];
    const focused = document.activeElement === field;
    field.replaceChildren(...next);
    field.disabled = !options[index].length || index === loading;
    field.value = selected[index];
    if (focused && !field.disabled) field.focus({preventScroll:true});
  });
  const path = selected.map((value,index) => options[index].find(x => x.id === value)?.name).filter(Boolean);
  $('path').replaceChildren();
  if (!path.length) {
    const v = document.createElement('span'); v.dataset.t = 'noSelection'; v.textContent = t('noSelection'); $('path').append(v);
  }
  path.forEach((name,index) => {
    if (index) {
      const separator = document.createElement('span');
      separator.textContent = '›'; separator.setAttribute('aria-hidden','true'); $('path').append(separator);
    }
    const item = document.createElement('span'); item.textContent = name; $('path').append(item);
  });
  $('place-detail').textContent = t(detail);
  $('status').textContent = clickNote ? t(clickNote) : status ? t(status) : '';
  $('retry').hidden = !retryAction;
  $('copy-link').disabled = !selected[0];
  $('request-url').value = apiURL();
  $('open-json').href = current;
  if (data) {
    const names = data.wards || data.districts || data.regions;
    const key = data.wards ? 'wards' : data.districts ? 'districts' : 'regions';
    const sample = {...data, [key]:names.slice(0,4)};
    $('response').textContent = JSON.stringify(sample,null,2)+(names.length>4?'\n…':'');
  } else $('response').textContent = '';
  if (metadata) $('source-counts').textContent = t('counts')(metadata.counts);
}
async function get(path, signal) {
  const response = await fetch(path,{signal,headers:{Accept:'application/json'}});
  if (!response.ok) throw Error('Unsuccessful response');
  return response.json();
}
async function load(index, restore=[]) {
  controller?.abort();
  const active = new AbortController();
  controller = active;
  const previous = selected[index];
  for (let i=index;i<3;i++) { options[i]=[]; selected[i]=''; }
  const path = requestPath(index);
  current = path; data = null;
  if (index <= 1) coverage = null;
  loading = index; status=''; retryAction = null; emit();
  try {
    const info = await get(path,active.signal);
    if (active.signal.aborted) return;
    const next = [info.regions,info.districts,info.wards][index];
    if (!Array.isArray(next)) throw Error('Incomplete response');
    options[index] = index===2 ? next.map(x=>({id:x,name:x})) : next;
    loading = -1;
    current = path; data = info;
    if (index === 1 && info.notice?.code === 'pemba_parent_dispute') coverage = info.notice;
    detail = index===0 ? 'go' : index===1 ? next.length ? 'readyDistrict' : 'noDistrict' :
      info.status === 'ambiguous' ? 'ambiguous' : info.status === 'missing' ? 'missing' : next.length ? 'readyWard' : 'noWard';
    const choice = restore[index] || previous;
    if (choice) {
      if (options[index].some(x=>x.id===choice)) {
        selected[index] = choice;
        if (index<2) { emit(); await load(index+1,restore); return; }
        detail = 'resolved';
      } else status = 'unavailable';
    }
    window.history.replaceState(null,'',resultLink());
  } catch (err) {
    if (active.signal.aborted) return;
    loading = -1;
    status = 'failure';
    retryAction = () => load(index,restore);
  }
  emit();
}
nodes.forEach((field,index) => field.addEventListener('change',() => {
  selected[index] = field.value;
  clickNote = '';
  if (index===2) {
    detail = selected[2] ? 'resolved' : 'readyWard';
    window.history.replaceState(null,'',resultLink());
    emit(); return;
  }
  if (selected[index]) {
    detail = index===0 ? 'readyDistrict' : 'readyWard';
    for (let i=index+1;i<3;i++) selected[i]='';
    load(index+1);
    return;
  }
  controller?.abort(); loading=-1; retryAction=null; status='';
  for (let i=index+1;i<3;i++) { selected[i]=''; options[i]=[]; }
  detail = index===0?'go':'readyDistrict';
  window.history.replaceState(null,'',resultLink());
  load(0,selected.slice());
}));
$('retry').addEventListener('click',()=>retryAction?.());
$('language').addEventListener('click',()=>{
  lang=lang==='sw'?'en':'sw';
  try { localStorage.setItem('tzgeo:lang',lang); } catch {}
  emit();
});
async function copy(value) {
  let note = 'copied';
  try { await navigator.clipboard.writeText(await value); }
  catch { note = 'copyError'; }
  clickNote = note; emit(); clearTimeout(noteTimer);
  noteTimer = setTimeout(() => {clickNote='';emit();},2800);
}
$('copy-request').addEventListener('click',()=>copy("curl -fsS '"+apiURL()+"'"));
$('copy-link').addEventListener('click',()=>copy(resultLink().href));
$('copy-component').addEventListener('click',()=>copy(fetch('/geo-assets/location-picker.html').then(r=>{if(!r.ok)throw Error();return r.text();})));
document.querySelector('.top a[href="#developers"]').addEventListener('click',()=>$('developer-open').open=true);
if (location.hash==='#developers') $('developer-open').open=true;
get(root+'metadata/').then(x=>{metadata=x;emit();}).catch(()=>{});
load(0,wanted());
