'use strict';
const $ = (id) => document.getElementById(id);
const fmt = (n,d=3) => new Intl.NumberFormat('es-PE',{minimumFractionDigits:d,maximumFractionDigits:d}).format(n);
const nominal = {
  trioleina_kg_h:100, metanol_kg_h:32.57094018493638, temperatura_C:55,
  diametro_mm:80, longitud_m:2.5699047076566637, presion_bar:2,
  densidad_kg_L:0.8552028572395359, C_KOH_mol_L:0.11498150523367924,
  modelo:'arrhenius'
};
let resultado = null;
let referencias = null;
let liveTimer = null;
let chartResize = null;
function toast(text){const e=$('toast');e.textContent=text;e.classList.add('show');clearTimeout(e._timer);e._timer=setTimeout(()=>e.classList.remove('show'),3600)}
function setTab(tab){
  for(const n of document.querySelectorAll('.nav-link'))n.classList.toggle('active',n.dataset.tab===tab);
  for(const n of document.querySelectorAll('.screen')){const show=n.id===`view-${tab}`;n.classList.toggle('is-active',show);n.hidden=!show;}
  $('breadcrumb').textContent=({simulador:'REACTOR PFR',dwsim:'RESULTADOS DWSIM',codigo:'CÓDIGO PYTHON',metodo:'METODOLOGÍA'})[tab]||'REACTOR PFR';
  window.location.hash=tab;
  window.scrollTo({top:0,behavior:'instant'});
  if(tab==='simulador')requestAnimationFrame(()=>resultado&&drawConversion(resultado.perfil));
  if(tab==='dwsim')requestAnimationFrame(()=>referencias&&drawStage(referencias.etapas));
}
function inputs(){let x={};for(const k of Object.keys(nominal)){x[k]=k==='modelo'?$(k).value:Number($(k).value);}return x}
function showError(message){$('alerts').innerHTML='';const p=document.createElement('div');p.className='alert error';p.textContent=message;$('alerts').appendChild(p);$('resultStatus').innerHTML='<span class="tiny-dot"></span>Revisar entradas'}
async function simulate(){
  const form=$('simForm');
  if(!form.reportValidity())return;
  const run=$('runBtn');run.disabled=true;run.firstElementChild.textContent='Calculando con Python...';
  try{
    const response=await fetch('/api/simular',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(inputs())});
    const data=await response.json();
    if(!response.ok)throw new Error(data.error||'No se pudo realizar el cálculo.');
    resultado=data;renderResult(data);
  }catch(err){showError(err.message)}finally{run.disabled=false;run.firstElementChild.textContent='Ejecutar simulación Python'}
}
function renderResult(d){
  const vars=d.variables, r=d.resultados;
  $('conversionVal').textContent=fmt(r.conversion_pct,4)+' %';
  $('fameVal').textContent=fmt(r.produccion_FAME_teorica_kg_h,3)+' kg/h';
  $('volumeVal').textContent=fmt(vars.volumen_L,3)+' L';
  $('tauVal').textContent=fmt(vars.tiempo_espacial_min,3)+' min';
  $('outTG').textContent=fmt(r.salida_reactor_kg_h.Trioleina,5);
  $('outMEOH').textContent=fmt(r.salida_reactor_kg_h.Metanol,5);
  $('outFAME').textContent=fmt(r.salida_reactor_kg_h['Oleato de metilo (FAME)'],5);
  $('outGLY').textContent=fmt(r.salida_reactor_kg_h.Glicerol,5);
  $('outResidual').textContent=r.residuo_masa_kg_h.toExponential(2)+' kg/h';
  $('solverNote').textContent=`RK45: ${vars.pasos_rk45} pasos · error analítica = ${r.error_RK45_analitica_pp.toExponential(2)} pp · k₁ = ${fmt(vars.k1_L2_mol2_min,6)}`;
  $('resultStatus').innerHTML='<span class="tiny-dot"></span>Python calculado';
  $('alerts').innerHTML='';
  const avisos=d.avisos||[];
  for(const message of avisos){const p=document.createElement('div');p.className='alert';p.textContent=message;$('alerts').appendChild(p)}
  requestAnimationFrame(()=>drawConversion(d.perfil));
}
function canvasSetup(id){
  const canvas=$(id); if(!canvas)return null;
  const rect=canvas.getBoundingClientRect();
  if(rect.width<50||rect.height<50)return null;
  const dpi=Math.min(window.devicePixelRatio||1,2);
  canvas.width=Math.round(rect.width*dpi);canvas.height=Math.round(rect.height*dpi);
  const ctx=canvas.getContext('2d');ctx.setTransform(dpi,0,0,dpi,0,0);ctx.clearRect(0,0,rect.width,rect.height);
  return {ctx,w:rect.width,h:rect.height};
}
function plotProfile(canvasId, points, xKey, yKey, maxX, maxY, xLabel, yLabel){
  const setup=canvasSetup(canvasId);if(!setup||!points.length)return;
  const {ctx,w,h}=setup;
  const m={left:44,right:16,top:17,bottom:36};const pw=w-m.left-m.right,ph=h-m.top-m.bottom;
  ctx.font='10px Segoe UI,Arial';ctx.textAlign='right';ctx.textBaseline='middle';
  for(let i=0;i<=4;i++){
    const y=m.top+ph-i*ph/4;
    ctx.strokeStyle='#e9e9e9';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(m.left,y);ctx.lineTo(m.left+pw,y);ctx.stroke();
    ctx.fillStyle='#909090';ctx.fillText(fmt(maxY*i/4, i===0?0:0),m.left-10,y);
  }
  ctx.fillStyle='#919191';ctx.textAlign='center';ctx.textBaseline='top';
  for(let i=0;i<=4;i++){
    const x=m.left+i*pw/4;
    ctx.fillText(fmt(maxX*i/4,maxX<10?1:0),x,m.top+ph+9);
  }
  ctx.textAlign='center';ctx.fillText(xLabel,m.left+pw/2,h-10);
  ctx.save();ctx.translate(11,m.top+ph/2);ctx.rotate(-Math.PI/2);ctx.fillText(yLabel,0,0);ctx.restore();
  const px=(val)=>m.left+(val/maxX)*pw;
  const py=(val)=>m.top+ph-(val/maxY)*ph;
  ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(px(p[xKey]),py(p[yKey])):ctx.moveTo(px(p[xKey]),py(p[yKey])));
  ctx.strokeStyle='#1a1a1a';ctx.lineWidth=2.5;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();
  const last=points[points.length-1];let x=px(last[xKey]),y=py(last[yKey]);
  ctx.fillStyle='#1a1a1a';ctx.beginPath();ctx.arc(x,y,4.5,0,2*Math.PI);ctx.fill();
  ctx.fillStyle='#222';ctx.font='650 11px Segoe UI';ctx.textAlign='right';ctx.textBaseline='bottom';
  ctx.fillText(fmt(last[yKey],2)+(yKey==='conversion_pct'?'%':' °C'),Math.min(w-9,x+7),Math.max(16,y-8));
}
function drawConversion(p){const maxX=Math.max(.1,p[p.length-1].longitud_m);plotProfile('convChart',p,'longitud_m','conversion_pct',maxX,100,'Longitud (m)','Conversión (%)')}
function drawStage(rows){plotProfile('stageChart',rows.map(x=>({numero:x.numero,temperatura_C:x.temperatura_C})),'numero','temperatura_C',12,150,'Etapa','T (°C)')}
function dlCSV(name,text){
  const b=new Blob(['\ufeff'+text],{type:'text/csv;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1200);
}
function exportProfile(){if(!resultado){toast('Ejecute primero una simulación.');return;}
 const d=resultado;const lines=['BioSim V31;predicción cinética PFR en Python;NO DWSIM','Temperatura °C;'+d.entradas.temperatura_C,'Trioleína kg/h;'+d.entradas.trioleina_kg_h,'Metanol total kg/h;'+d.entradas.metanol_kg_h,'Densidad kg/L;'+d.entradas.densidad_kg_L,'Volumen L;'+d.variables.volumen_L,'Tiempo min;'+d.variables.tiempo_espacial_min,'Modelo;'+d.entradas.modelo,'Longitud m;Tiempo min;Conversión %',...d.perfil.map(p=>[p.longitud_m,p.tiempo_min,p.conversion_pct].map(v=>String(v).replace('.',',')).join(';'))];
 dlCSV('BioSim_V31_Perfil_PFR_Python.csv',lines.join('\r\n'));toast('Perfil CSV descargado correctamente.');
}
function tableRow(label,b,m,digits=3){return `<tr><td>${label}</td><td>${fmt(b,digits)}</td><td>${fmt(m,digits)}</td></tr>`}
function renderRef(d){
  const b=d.base,m=d.mejorado;
  $('dBaseConv').textContent=fmt(b.X_TG_pct,4)+' %';
  $('dMejConv').textContent=fmt(m.X_TG_pct,4)+' %';
  $('dRecovered').textContent=fmt(m.metanol_recuperado_kg_h,4)+' kg/h';
  $('dSaving').textContent=fmt((b.metanol_fresco_kg_h-m.metanol_fresco_kg_h)/b.metanol_fresco_kg_h*100,2)+' %';
  $('comparisonRows').innerHTML=[
    tableRow('Conversión TG (%)',b.X_TG_pct,m.X_TG_pct,4),
    tableRow('Metanol fresco (kg/h)',b.metanol_fresco_kg_h,m.metanol_fresco_kg_h,4),
    tableRow('Metanol recirculado (kg/h)',b.metanol_recuperado_kg_h,m.metanol_recuperado_kg_h,4),
    tableRow('FAME en producto (kg/h)',b.FAME_producto_kg_h,m.FAME_producto_kg_h,4),
    tableRow('FAME a la salida PFR (kg/h)',b.FAME_reactor_kg_h,m.FAME_reactor_kg_h,4)
  ].join('');
  const facts=[['Etapas de DCOL-1',m.etapas],['Etapa de alimentación',m.etapa_alimentacion],['Presión nominal',fmt(m.presion_columna_bar,2)+' bar'],['Reflujo nominal',fmt(m.reflujo_nominal,2)],['Recuperación de metanol',fmt(m.recuperacion_metanol_columna_pct,2)+' %'],['Condensador',fmt(m.condenser_kW,4)+' kW'],['Rehervidor',fmt(m.reboiler_kW,4)+' kW']];
  $('dcolFacts').innerHTML=facts.map(([a,b])=>`<div><span>${a}</span><strong>${b}</strong></div>`).join('');
  const max=Math.max(...d.barrido.map(x=>x.rehervidor_kW));
  $('refluxBars').innerHTML=d.barrido.map(x=>`<div class="barrow"><span>R = ${fmt(x.reflujo,2)}</span><div class="dual-bars"><i style="width:${(x.condensador_kW/max*100).toFixed(1)}%"></i><i class="light" style="width:${(x.rehervidor_kW/max*100).toFixed(1)}%"></i></div><strong>${fmt(x.condensador_kW,2)} / ${fmt(x.rehervidor_kW,2)}</strong></div>`).join('')+'<div class="barlegend"><span>Condensador</span><span>Rehervidor</span></div>';
  requestAnimationFrame(()=>drawStage(d.etapas));
}
async function initialize(){
  for(const button of document.querySelectorAll('.nav-link'))button.addEventListener('click',()=>setTab(button.dataset.tab));
  $('simForm').addEventListener('submit',e=>{e.preventDefault();clearTimeout(liveTimer);simulate()});
  $('resetBtn').addEventListener('click',()=>{for(const [k,v] of Object.entries(nominal))$(k).value=v;simulate();toast('Condiciones nominales V31 restablecidas.')});
  $('downloadProfile').addEventListener('click',exportProfile);
  for(const input of document.querySelectorAll('#simForm input,#simForm select'))input.addEventListener('change',()=>{clearTimeout(liveTimer);liveTimer=setTimeout(simulate,300)});
  window.addEventListener('resize',()=>{clearTimeout(chartResize);chartResize=setTimeout(()=>{if(resultado&&$('view-simulador').classList.contains('is-active'))drawConversion(resultado.perfil);if(referencias&&$('view-dwsim').classList.contains('is-active'))drawStage(referencias.etapas)},130)});
  const hash=(window.location.hash||'#simulador').replace('#','');setTab(['simulador','dwsim','codigo','metodo'].includes(hash)?hash:'simulador');
  try{
    const health=await fetch('/api/health');if(!health.ok)throw new Error();
    $('serverDot').classList.add('online');$('serverText').textContent='Motor Python conectado';
  }catch(err){$('serverDot').classList.add('offline');$('serverText').textContent='Motor Python no disponible';}
  try{const r=await fetch('/api/referencias');if(r.ok){referencias=await r.json();renderRef(referencias);}}catch(err){toast('No se pudieron leer las referencias DWSIM.');}
  await simulate();
}
document.addEventListener('DOMContentLoaded',initialize);
