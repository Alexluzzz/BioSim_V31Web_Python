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
  $('breadcrumb').textContent=({portada:'PORTADA',simulador:'REACTOR PFR',dwsim:'RESULTADOS DWSIM',economia:'BALANCE ECONÓMICO',bibliografia:'BIBLIOGRAFÍA Y MATRICES',codigo:'CÓDIGO PYTHON',metodo:'METODOLOGÍA'})[tab]||'REACTOR PFR';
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
 const d=resultado;const lines=['BioSim V32;predicción cinética PFR en Python;NO DWSIM','Temperatura °C;'+d.entradas.temperatura_C,'Trioleína kg/h;'+d.entradas.trioleina_kg_h,'Metanol total kg/h;'+d.entradas.metanol_kg_h,'Densidad kg/L;'+d.entradas.densidad_kg_L,'Volumen L;'+d.variables.volumen_L,'Tiempo min;'+d.variables.tiempo_espacial_min,'Modelo;'+d.entradas.modelo,'Longitud m;Tiempo min;Conversión %',...d.perfil.map(p=>[p.longitud_m,p.tiempo_min,p.conversion_pct].map(v=>String(v).replace('.',',')).join(';'))];
 dlCSV('BioSim_V32_Perfil_PFR_Python.csv',lines.join('\r\n'));toast('Perfil CSV descargado correctamente.');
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
  if(d.auditoria_v32){
    const a=d.auditoria_v32;
    const parts=[
      ['Calor suministrado (kW)',a.calor_suministrado_base_kW,a.calor_suministrado_mejorado_kW,6],
      ['Calor retirado (kW, magnitud)',a.calor_retirado_base_kW,a.calor_retirado_mejorado_kW,6],
      ['Residuo energético (kW)',a.residuo_energia_base_kW,a.residuo_energia_mejorado_kW,9],
      ['Residuo másico (kg/h)',a.residuo_masa_base_kg_h,a.residuo_masa_mejorado_kg_h,8]
    ];
    $('energyAuditRows').innerHTML=parts.map(r=>tableRow(r[0],r[1],r[2],r[3])).join('');
    $('r1AuditFacts').innerHTML=[
      ['R-1 histórico: R=0,80',a.error_masico_R1_reflujo_0_80_kg_h.toExponential(5).replace('.',',')+' kg/h'],
      ['R-1 histórico: R=0,90',fmt(a.error_masico_R1_reflujo_0_90_kg_h,10)+' kg/h'],
      ['R-1 nominal: R=1,00',fmt(a.error_masico_R1_reflujo_1_00_kg_h,9)+' kg/h'],
      ['R-1 histórico: R=1,10',a.error_masico_R1_reflujo_1_10_kg_h.toExponential(5).replace('.',',')+' kg/h'],
      ['Tolerancia de masa R-1',fmt(a.tolerancia_masica_R1_kg_h,4)+' kg/h']
    ].map(([k,v])=>`<div><span>${k}</span><strong>${v}</strong></div>`).join('');
  }
  requestAnimationFrame(()=>drawStage(d.etapas));
}


// Economia: valores DWSIM guardados; solo los supuestos monetarios se modifican.
let econResult = null;
let econConfig = null;
let bibData = null;
let econTimer = null;
const ecoIds = {
  precio_bajo_usd_kg:'e_price1',
  precio_alto_usd_kg:'e_price2',
  tarifa_usd_kWh:'e_tariff',
  cop:'e_cop',
  eficiencia_calefaccion:'e_eff',
  horas_anuales:'e_hours'
};
function econInputs(){const result={};for(const [key,id] of Object.entries(ecoIds))result[key]=Number($(id).value);return result;}
function money(x,d=2){return fmt(x,d)+' USD';}
function econError(message){$('econStatus').textContent='Error de cálculo';$('econAlerts').textContent=message;$('econAlerts').className='alert error';}
async function econSimulate(){
  if(!$('econForm').reportValidity())return;
  const run=$('econRun');run.disabled=true;run.firstElementChild.textContent='Calculando...';
  try{
    const response=await fetch('/api/economia',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(econInputs())});
    const value=await response.json();
    if(!response.ok)throw new Error(value.error||'No se pudo calcular el escenario.');
    econResult=value;renderEconomy(value);$('econAlerts').textContent='';$('econAlerts').className='';
  }catch(err){econError(err.message)}finally{run.disabled=false;run.firstElementChild.textContent='Recalcular con Python';}
}
function renderEconomy(d){
  const e1=d.escenarios[0],e2=d.escenarios[1],v=d.variables;
  $('e_saved1').textContent=money(e1.ahorro_parcial_usd_h,3)+'/h';
  $('e_saved2').textContent=money(e2.ahorro_parcial_usd_h,3)+'/h';
  $('e_energy').textContent=fmt(v.potencia_electrica_incremental_kW,3)+' kW';
  $('e_year1').textContent=money(e1.ahorro_parcial_usd_anio,0)+'/año';
  $('econStatus').innerHTML='<span class="tiny-dot"></span>Calculado en Python';
  const rows=[
    ['Metanol BASE (USD/h)',e1.coste_metanol_base_usd_h,e2.coste_metanol_base_usd_h],
    ['Metanol MEJORADO (USD/h)',e1.coste_metanol_mejorado_usd_h,e2.coste_metanol_mejorado_usd_h],
    ['Ahorro en metanol (USD/h)',e1.ahorro_metanol_usd_h,e2.ahorro_metanol_usd_h],
    ['Electricidad adicional (USD/h)',e1.coste_electricidad_incremental_usd_h,e2.coste_electricidad_incremental_usd_h],
    ['AHORRO PARCIAL (USD/h)',e1.ahorro_parcial_usd_h,e2.ahorro_parcial_usd_h],
    ['Proyección (USD/año)',e1.ahorro_parcial_usd_anio,e2.ahorro_parcial_usd_anio]
  ];
  $('e_breakdown').innerHTML=rows.map((x,i)=>`<tr class="${i>=4?'summary-row':''}"><td>${x[0]}</td><td>${fmt(x[1],i===5?0:3)}</td><td>${fmt(x[2],i===5?0:3)}</td></tr>`).join('');
  const max=Math.max(Math.abs(e1.ahorro_parcial_usd_h),Math.abs(e2.ahorro_parcial_usd_h),0.01);
  $('econBars').innerHTML=d.escenarios.map((x,i)=>{
     const width=(Math.abs(x.ahorro_parcial_usd_h)/max*100).toFixed(1);
     const negative=x.ahorro_parcial_usd_h<0;
     return `<div class="eco-bar-row"><span>Escenario ${i+1}</span><div class="eco-track"><i class="${negative?'negative':''}" style="width:${width}%"></i></div><strong>${fmt(x.ahorro_parcial_usd_h,2)} USD/h</strong></div>`;
  }).join('');
  const facts=[['Metanol fresco evitado',fmt(v.metanol_evitable_kg_h,4)+' kg/h'],
  ['Ahorro de metanol fresco',fmt(v.ahorro_metanol_fresco_pct,2)+' %'],
  ['Calentamiento equivalente',fmt(v.electricidad_calefaccion_kW,4)+' kW'],
  ['Refrigeración equivalente',fmt(v.electricidad_refrigeracion_kW,4)+' kW'],
  ['Bombeo equivalente',fmt(v.electricidad_bomba_kW,6)+' kW'],
  ['Precio de equilibrio del MeOH',fmt(v.precio_equilibrio_metanol_usd_kg,4)+' USD/kg'],
  ['Ahorro anual, escenario 2',money(e2.ahorro_parcial_usd_anio,0)]];
  $('e_facts').innerHTML=facts.map(([a,b])=>`<div><span>${a}</span><strong>${b}</strong></div>`).join('');
}
function exportEconomy(){
  if(!econResult){toast('Primero ejecute el cálculo económico.');return;}
  const e=econResult; const lines=[
    'BioSim V32;Evaluación económica PARCIAL;Estado nominal DWSIM V31',
    'Escenario;Precio metanol (USD/kg);Costo MeOH BASE (USD/h);Costo MeOH MEJORADO (USD/h);Electricidad incremental (USD/h);Ahorro parcial (USD/h);Proyección (USD/año)',
    ...e.escenarios.map(r=>[r.nombre,r.precio_metanol_usd_kg,r.coste_metanol_base_usd_h,r.coste_metanol_mejorado_usd_h,r.coste_electricidad_incremental_usd_h,r.ahorro_parcial_usd_h,r.ahorro_parcial_usd_anio].map(x=>typeof x==='number'?String(x).replace('.',','):x).join(';')),
    'Tarifa electricidad USD/kWh;'+e.entradas.tarifa_usd_kWh,
    'COP;'+e.entradas.cop,
    'Eficiencia calefaccion;'+e.entradas.eficiencia_calefaccion,
    'Horas/año;'+e.entradas.horas_anuales,
    'Aclaración;No representa rentabilidad industrial ni recalcula DWSIM'
  ];
  dlCSV('BioSim_V32_Balance_Economico_Parcial.csv',lines.join('\r\n'));toast('Escenarios económicos descargados como CSV.');
}
function econInitConfig(data){
  econConfig=data;
  const prices=data.parametros;
  $('e_price1').value=prices.precio_metanol_bajo_usd_kg;
  $('e_price2').value=prices.precio_metanol_alto_usd_kg;
  $('e_tariff').value=prices.precio_electricidad_usd_kWh;
  $('e_cop').value=prices.cop_refrigeracion;
  $('e_eff').value=data.eficiencia_calefaccion_hipotesis;
  $('e_hours').value=data.horas_anuales_hipotesis;
  const box=$('e_sources');box.replaceChildren();
  for(const s of data.fuentes_precios){
    const div=document.createElement('div');const link=document.createElement('a');
    link.href=s.url;link.target='_blank';link.rel='noopener noreferrer';link.textContent=s.organismo+' ↗';
    div.appendChild(link);
    const p=document.createElement('p');p.textContent=s.variable+'. '+s.nota;div.appendChild(p);box.appendChild(div);
  }
}
// Tablas bibliograficas: datos solo procedentes de los anexos y del Excel del grupo.
function bibCell(value){const td=document.createElement('td');td.textContent=value==null?'':String(value);return td;}
function bibDOI(link,doi){const td=document.createElement('td');if(link){const a=document.createElement('a');a.href=link;a.target='_blank';a.rel='noopener noreferrer';a.textContent=doi+' ↗';td.appendChild(a);}else td.textContent=doi||'—';return td;}
function bibTable(target,records,fields,doiField){
  const body=$(target);body.replaceChildren();
  for(const d of records){
    const tr=document.createElement('tr');
    for(const field of fields){
      if(field===doiField)tr.appendChild(bibDOI(d.enlace,d.DOI));
      else tr.appendChild(bibCell(typeof field==='function'?field(d):d[field]));
    }body.appendChild(tr);
  }
}
function renderBib(data){
  bibData=data;
  $('bibCountReferences').textContent=data.referencias_completas.length;
  $('bibCountMatrix').textContent=data.bibliografia.length;
  $('bibCountCorrections').textContent=data.correcciones.length;
  filterBibliography();
  bibTable('bibTraceRows',data.bibliografia,[d=>d.Autores+' ('+d.Año+')',d=>d.Revista+' · '+d.DOI,'Ecuación o datos y unidades','Aplicación en Colab / artículo']);
  bibTable('bibCorrectionsRows',data.correcciones,['N.º','Observación','Estado','Cambio incorporado','Evidencia','Evidencia y alcance']);
  const ol=$('bibAllReferences');ol.replaceChildren();
  for(const r of data.referencias_completas){
    const li=document.createElement('li');li.value=r.numero;
    const span=document.createElement('span');span.textContent=r.referencia+' ';li.appendChild(span);
    if(r.enlace){const a=document.createElement('a');a.href=r.enlace;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Abrir fuente ↗';li.appendChild(a);}
    ol.appendChild(li);
  }
}
function filterBibliography(){
  if(!bibData)return;
  const q=$('bibSearch').value.trim().toLowerCase();
  const rows=bibData.bibliografia.filter(d=>Object.values(d).join(' ').toLowerCase().includes(q));
  bibTable('bibRows',rows,[d=>d.Autores+' · '+d.Año,'Sistema / equipo','Ecuación o datos y unidades','Validez','DOI'],'DOI');
  $('bibShowing').textContent=rows.length+' de '+bibData.bibliografia.length+' referencias visibles.';
}

function renderTeam(data){
  const authors=$('coverAuthors');
  if(authors&&Array.isArray(data.autores)){
    authors.replaceChildren();
    for(const name of data.autores){
      const item=document.createElement('li');
      item.appendChild(document.createTextNode(name));
      const orcid=(data.orcid_autores||{})[name];
      if(orcid){
        const a=document.createElement('a');a.className='cover-orcid';
        a.href='https://orcid.org/'+orcid;a.target='_blank';a.rel='noopener noreferrer';
        a.textContent='ORCID: '+orcid;item.appendChild(a);
      }
      authors.appendChild(item);
    }
  }
  if($('coverAdvisor'))$('coverAdvisor').textContent=data.asesor||'Dr. Raymundo Máximo del Carmen Carranza Noriega';
  const oa=$('advisorOrcid');if(oa&&data.orcid_asesor){oa.textContent='ORCID: '+data.orcid_asesor;oa.href='https://orcid.org/'+data.orcid_asesor;}
  if($('coverInstitution'))$('coverInstitution').textContent=(data.universidad||'Universidad Nacional del Callao')+' · '+(data.facultad||'Ingeniería Química');
}

async function initialize(){
  for(const button of document.querySelectorAll('.nav-link'))button.addEventListener('click',()=>setTab(button.dataset.tab));
  for(const button of document.querySelectorAll('[data-goto]'))button.addEventListener('click',()=>setTab(button.dataset.goto));
  $('simForm').addEventListener('submit',e=>{e.preventDefault();clearTimeout(liveTimer);simulate()});
  $('resetBtn').addEventListener('click',()=>{for(const [k,v] of Object.entries(nominal))$(k).value=v;simulate();toast('Condiciones nominales V32 restablecidas (DWSIM nativo V31).')});
  $('downloadProfile').addEventListener('click',exportProfile);
  $('econForm').addEventListener('submit',e=>{e.preventDefault();clearTimeout(econTimer);econSimulate()});
  $('econReset').addEventListener('click',()=>{if(econConfig){econInitConfig(econConfig);econSimulate();toast('Hipótesis económicas V32 restablecidas.');}});
  $('e_download').addEventListener('click',exportEconomy);
  $('bibSearch').addEventListener('input',filterBibliography);
  for(const input of document.querySelectorAll('#econForm input'))input.addEventListener('change',()=>{clearTimeout(econTimer);econTimer=setTimeout(econSimulate,400)});
  for(const input of document.querySelectorAll('#simForm input,#simForm select'))input.addEventListener('change',()=>{clearTimeout(liveTimer);liveTimer=setTimeout(simulate,300)});
  window.addEventListener('resize',()=>{clearTimeout(chartResize);chartResize=setTimeout(()=>{if(resultado&&$('view-simulador').classList.contains('is-active'))drawConversion(resultado.perfil);if(referencias&&$('view-dwsim').classList.contains('is-active'))drawStage(referencias.etapas)},130)});
  const hash=(window.location.hash||'#portada').replace('#','');setTab(['portada','simulador','dwsim','economia','bibliografia','codigo','metodo'].includes(hash)?hash:'portada');
  try{
    const health=await fetch('/api/health');if(!health.ok)throw new Error();
    $('serverDot').classList.add('online');$('serverText').textContent='Motor Python conectado';
  }catch(err){$('serverDot').classList.add('offline');$('serverText').textContent='Motor Python no disponible';}
  try{const response=await fetch('/api/equipo');if(response.ok)renderTeam(await response.json());}catch(err){/* La portada muestra los nombres de respaldo. */}
  try{const r=await fetch('/api/referencias');if(r.ok){referencias=await r.json();renderRef(referencias);}}catch(err){toast('No se pudieron leer las referencias DWSIM.');}
  try{const r=await fetch('/api/economia/configuracion');if(!r.ok)throw new Error();econInitConfig(await r.json());await econSimulate();}catch(err){econError('No se pudo obtener la configuración económica.');}
  try{const r=await fetch('/api/bibliografia');if(!r.ok)throw new Error();renderBib(await r.json());}catch(err){toast('No se pudo cargar la matriz bibliográfica.');}
  await simulate();
}
document.addEventListener('DOMContentLoaded',initialize);
