"""BioSim V32 para Streamlit Community Cloud (interfaz alternativa gratuita).

La aplicacion de escritorio con diseño propio esta en app.py y web/.
Ambas reutilizan exactamente el motor core/pfr.py.
"""
from pathlib import Path
import json
import csv
import io

import streamlit as st

from core.pfr import Entradas, simular, DIAMETRO_NOM_MM, LONGITUD_NOM_M
from core.economia import evaluar, DEFAULT

ROOT = Path(__file__).resolve().parent
REF = json.loads((ROOT / 'data' / 'referencias_dwsim_v32.json').read_text(encoding='utf-8'))

st.set_page_config(page_title='BioSim V32 · Biodiésel',page_icon='⚗',layout='wide',initial_sidebar_state='expanded')
st.markdown("""
<style>
  .stApp{background:#f7f7f6;color:#141414}
  .block-container{max-width:1290px;padding-top:2rem}
  h1,h2,h3{letter-spacing:-.04em;color:#141414}
  [data-testid="stMetric"]{background:white;border:1px solid #ddd;border-radius:8px;padding:15px}
  [data-testid="stSidebar"]{border-right:1px solid #ddd}
</style>
""",unsafe_allow_html=True)

st.sidebar.markdown('## BioSim V32')
st.sidebar.caption('Laboratorio digital · UNAC / Grupo 02')
view=st.sidebar.radio('Navegación',['Portada','Reactor PFR','Resultados DWSIM','Balance económico','Bibliografía y matrices','Código Python','Método y límites'])
st.sidebar.divider()
st.sidebar.caption('Modelo cinético calculado con Python. Los datos DWSIM son estados guardados; no hay motor DWSIM en la web.')

if view=='Portada':
    t=json.loads((ROOT/'data'/'equipo_v32.json').read_text(encoding='utf-8'))
    st.caption(f"{t['universidad'].upper()} / {t['facultad'].upper()}")
    st.title('BioSim V32 · Artículo V33')
    st.subheader('Simulación y análisis de la producción de biodiésel')
    st.markdown('[Datos y código en Zenodo · DOI 10.5281/zenodo.25106646](https://doi.org/10.5281/zenodo.25106646)')
    st.caption('DOI reservado al cierre editorial; acceso sujeto a publicación del depósito.')
    st.write('Plataforma académica con un PFR calculado en Python y resultados DWSIM V31 guardados. Incluye evaluación económica parcial, referencias y matrices.')
    st.divider()
    a,b=st.columns([1.5,1])
    with a:
        st.subheader('Autores del artículo — Grupo 02')
        for n in t['autores']:
            author_id=t.get('orcid_autores',{}).get(n)
            st.markdown('- '+n+(f' · [ORCID: {author_id}](https://orcid.org/{author_id})' if author_id else ''))
    with b:
        st.subheader('Asesor del artículo científico')
        st.markdown('**'+t['asesor']+'**')
        st.markdown(f"[ORCID: {t['orcid_asesor']}](https://orcid.org/{t['orcid_asesor']})")
        st.caption(t['curso']+' · '+t['periodo'])
    st.info('Los datos DWSIM son estados guardados; las predicciones PFR y las cuentas económicas son modelos Python. No constituye validación experimental integral ni evaluación de rentabilidad.')

if view=='Reactor PFR':
    st.caption('01 / SIMULACIÓN PARAMÉTRICA')
    st.title('Del reactor al resultado.')
    st.write('Modifica la entrada de trioleína y metanol, temperatura y dimensiones del reactor PFR. La conversión se calcula en Python mediante RK45.')
    left,right=st.columns([1,1.8],gap='large')
    with left:
        st.subheader('Condiciones de entrada')
        tg=st.number_input('Trioleína (kg/h)',min_value=1.0,max_value=2500.0,value=100.0,step=1.0)
        meth=st.number_input('Metanol total al PFR (kg/h)',min_value=0.01,max_value=2500.0,value=32.57094018493638,step=1.0,format='%.6f')
        a,b=st.columns(2)
        with a: temp=st.number_input('Temperatura (°C)',min_value=20.0,max_value=90.0,value=55.0,step=1.0)
        with b: pressure=st.number_input('Presión (bar)',min_value=0.5,max_value=30.0,value=2.0,step=0.5)
        a,b=st.columns(2)
        with a: d=st.number_input('Diámetro (mm)',min_value=15.0,max_value=500.0,value=DIAMETRO_NOM_MM,step=5.0)
        with b: length=st.number_input('Longitud (m)',min_value=0.05,max_value=30.0,value=LONGITUD_NOM_M,step=0.1,format='%.5f')
        with st.expander('Parámetros avanzados'):
            rho=st.number_input('Densidad aparente (kg/L)',min_value=0.55,max_value=1.15,value=0.8552028572395359,format='%.9f')
            ck=st.number_input('KOH efectivo (mol/L)',min_value=0.001,max_value=0.6,value=0.11498150523367924,format='%.9f')
        mode=st.selectbox('Modelo cinético',['arrhenius','tabulada55','loocv'],format_func=lambda m:{'arrhenius':'Arrhenius global V31','tabulada55':'k₁ tabulada (55 °C)','loocv':'LOOCV sin 55 °C'}[m])
    try:
        model=Entradas.from_dict(dict(trioleina_kg_h=tg,metanol_kg_h=meth,temperatura_C=temp,presion_bar=pressure,diametro_mm=d,longitud_m=length,densidad_kg_L=rho,C_KOH_mol_L=ck,modelo=mode))
        out=simular(model)
    except ValueError as ex:
        st.error(str(ex))
        st.stop()
    r,v=out['resultados'],out['variables']
    with right:
        st.subheader('Resultados calculados')
        c1,c2=st.columns(2)
        c3,c4=st.columns(2)
        c1.metric('Conversión de TG',f"{r['conversion_pct']:.4f} %")
        c2.metric('FAME teórico',f"{r['produccion_FAME_teorica_kg_h']:.3f} kg/h")
        c3.metric('Volumen del reactor',f"{v['volumen_L']:.3f} L")
        c4.metric('Tiempo espacial',f"{v['tiempo_espacial_min']:.3f} min")
        st.markdown('#### Perfil axial de conversión')
        st.line_chart(out['perfil'],x='longitud_m',y='conversion_pct',x_label='Longitud del reactor (m)',y_label='Conversión (%)')
        st.markdown('#### Balance estequiométrico de salida')
        st.table([{'Componente':name,'Caudal (kg/h)':round(value,6)} for name,value in r['salida_reactor_kg_h'].items()])
        st.caption(f"Error RK45 vs. analítica: {r['error_RK45_analitica_pp']:.3e} puntos porcentuales. Residuo de masa: {r['residuo_masa_kg_h']:.3e} kg/h.")
        sio=io.StringIO();writer=csv.writer(sio);writer.writerow(['Longitud m','Tiempo min','Conversion %']);writer.writerows([[p['longitud_m'],p['tiempo_min'],p['conversion_pct']] for p in out['perfil']])
        st.download_button('Descargar perfil CSV',sio.getvalue().encode('utf-8-sig'),'perfil_pfr_biosim_v31.csv','text/csv')
        for warn in out['avisos']:
            st.info(warn)

elif view=='Resultados DWSIM':
    st.caption('02 / REFERENCIAS NATIVAS V31')
    st.title('BASE vs. MEJORADO V31')
    st.warning('Datos extraídos de archivos .dwxmz, NO una ejecución de DWSIM en Streamlit.')
    b,m=REF['base'],REF['mejorado']
    c=st.columns(4)
    c[0].metric('TG BASE',f"{b['X_TG_pct']:.4f} %")
    c[1].metric('TG MEJORADO',f"{m['X_TG_pct']:.4f} %")
    c[2].metric('MeOH recuperado',f"{m['metanol_recuperado_kg_h']:.4f} kg/h")
    c[3].metric('Ahorro de MeOH fresco',f"{100*(1-m['metanol_fresco_kg_h']/b['metanol_fresco_kg_h']):.2f} %")
    st.subheader('Auditoría energética V32 sobre estados guardados')
    ev=REF['auditoria_v32']
    st.table([{'Indicador':'Calor suministrado (kW)','BASE':ev['calor_suministrado_base_kW'],'MEJORADO V31':ev['calor_suministrado_mejorado_kW']},
       {'Indicador':'Calor retirado (kW)','BASE':ev['calor_retirado_base_kW'],'MEJORADO V31':ev['calor_retirado_mejorado_kW']},
       {'Indicador':'Residuo energético (kW)','BASE':ev['residuo_energia_base_kW'],'MEJORADO V31':ev['residuo_energia_mejorado_kW']}])
    st.caption('R-1: capturas R=0,80: 3,63934e-23 kg/h; R=0,90: 0,0000682412 kg/h; R=1,10: 2,79883e-23 kg/h. R=1,00 (nativo): 0,000395841 kg/h. Tolerancia: 0,0036 kg/h. Son corridas distintas, no una historia iterativa.')
    st.subheader('Comparación de proceso')
    st.table([{'Indicador':n,'BASE':b.get(k),'MEJORADO V31':m.get(k)} for n,k in [('Conversión TG (%)','X_TG_pct'),('Metanol fresco (kg/h)','metanol_fresco_kg_h'),('Metanol recuperado (kg/h)','metanol_recuperado_kg_h'),('FAME en producto (kg/h)','FAME_producto_kg_h'),('FAME generado en PFR (kg/h)','FAME_reactor_kg_h')]])
    c1,c2=st.columns(2)
    with c1:
        st.subheader('Cargas de DCOL-1 frente al reflujo')
        st.caption('Cuatro archivos DWXMZ disponibles y auditados por lectura XML. Las cifras de error histórico se conservan por separado; el recálculo nominal está documentado.')
        st.line_chart(REF['barrido'],x='reflujo',y=['condensador_kW','rehervidor_kW'])
        st.caption('Magnitudes absolutas de kW. DCOL-1 y R-1: convergencia documentada para reflujos 0,80, 0,90, 1,00 y 1,10. Los cuatro DWXMZ están incluidos; cargas leídas del XML, no nueva corrida.')
    with c2:
        st.subheader('Temperatura por etapa')
        st.line_chart(REF['etapas'],x='numero',y='temperatura_C',x_label='Etapa',y_label='T (°C)')
        st.caption('DCOL-1: 12 etapas, alimentación en etapa 6, presión 1 bar, condensador total.')


elif view=='Balance económico':
    st.caption('03 / EVALUACIÓN ECONÓMICA PARCIAL')
    st.title('Balance económico')
    st.info('Los caudales nominales proceden de DWSIM V31 guardado. Solo se modifican hipótesis de precio y energía. No hay una nueva ejecución de DWSIM ni cálculo de VAN/TIR.')
    c1,c2=st.columns([1,2],gap='large')
    with c1:
        st.subheader('Precios y supuestos')
        precio1=st.number_input('Metanol escenario 1 (USD/kg)',min_value=.01,max_value=5.0,value=DEFAULT['precio_bajo_usd_kg'],step=.01)
        precio2=st.number_input('Metanol escenario 2 (USD/kg)',min_value=.01,max_value=5.0,value=DEFAULT['precio_alto_usd_kg'],step=.01)
        tarifa=st.number_input('Electricidad (USD/kWh)',min_value=.001,max_value=3.,value=DEFAULT['tarifa_usd_kWh'],step=.000001,format='%.8f')
        cop=st.number_input('COP refrigeración',min_value=1.,max_value=12.,value=DEFAULT['cop'],step=.5)
        eff=st.number_input('Eficiencia calefacción',min_value=.25,max_value=1.,value=DEFAULT['eficiencia_calefaccion'],step=.05)
        horas=st.number_input('Horas anuales de operación',min_value=0.,max_value=8760.,value=float(DEFAULT['horas_anuales']),step=100.)
    try:
        ec=evaluar({'precio_bajo_usd_kg':precio1,'precio_alto_usd_kg':precio2,'tarifa_usd_kWh':tarifa,'cop':cop,'eficiencia_calefaccion':eff,'horas_anuales':horas})
    except ValueError as exc:
        st.error(str(exc));st.stop()
    with c2:
        a,b=ec['escenarios']
        x=ec['variables']
        m=st.columns(2)
        m[0].metric('Ahorro parcial escenario 1',f"{a['ahorro_parcial_usd_h']:.3f} USD/h")
        m[1].metric('Ahorro parcial escenario 2',f"{b['ahorro_parcial_usd_h']:.3f} USD/h")
        m=st.columns(2)
        m[0].metric('Electricidad incremental',f"{x['potencia_electrica_incremental_kW']:.3f} kW")
        m[1].metric('Proyección anual, escenario 1',f"{a['ahorro_parcial_usd_anio']:,.0f} USD/año")
        st.subheader('Comparación por escenario')
        st.dataframe([{'Escenario':row['nombre'],'Precio (USD/kg)':row['precio_metanol_usd_kg'],'MeOH BASE (USD/h)':row['coste_metanol_base_usd_h'],'MeOH MEJORADO (USD/h)':row['coste_metanol_mejorado_usd_h'],'Electricidad (USD/h)':row['coste_electricidad_incremental_usd_h'],'Ahorro parcial (USD/h)':row['ahorro_parcial_usd_h'],'Proyección (USD/año)':row['ahorro_parcial_usd_anio']} for row in ec['escenarios']],hide_index=True,use_container_width=True)
        st.caption(f"Metanol fresco evitado: {x['metanol_evitable_kg_h']:.4f} kg/h; umbral de precio: {x['precio_equilibrio_metanol_usd_kg']:.4f} USD/kg.")
        export=io.StringIO();w=csv.writer(export,delimiter=';')
        w.writerow(['Escenario','USD/kg','Ahorro parcial USD/h','Proyección USD/año'])
        for row in ec['escenarios']:w.writerow([row['nombre'],row['precio_metanol_usd_kg'],row['ahorro_parcial_usd_h'],row['ahorro_parcial_usd_anio']])
        st.download_button('Descargar balance económico CSV',export.getvalue().encode('utf-8-sig'),file_name='BioSim_V32_Economia.csv',mime='text/csv')
    st.latex(r'A_{parcial} = (\dot m_{MeOH,base} - \dot m_{MeOH,mej})P_{MeOH} - P_{elec} C_{kWh}')
    st.warning('No es utilidad neta, VAN o evaluación de rentabilidad. No incluye CAPEX, certificación de biodiésel, mantenimiento, mano de obra ni venta de subproductos.')
    st.caption('Fuentes de supuestos: Excel V32, hoja Economía; precios de referencia Methanex y tarifa Perú Osinergmin descritos en el artículo V33.')

elif view=='Bibliografía y matrices':
    st.caption('04 / FUENTES DEL GRUPO 02')
    st.title('Bibliografía y matrices')
    data=json.loads((ROOT/'data'/'bibliografia_y_matrices_v32.json').read_text('utf-8'))
    m=st.columns(3)
    m[0].metric('Referencias del artículo',len(data['referencias_completas']))
    m[1].metric('Artículos en matriz',len(data['bibliografia']))
    m[2].metric('Correcciones documentadas',len(data['correcciones']))
    st.subheader('Matriz bibliográfica')
    q=st.text_input('Filtrar artículos (autor, tema, año o DOI)',value='')
    filtered=[e for e in data['bibliografia'] if q.lower().strip() in str(e).lower()]
    st.dataframe(filtered,hide_index=True,use_container_width=True)
    st.download_button('Descargar matriz bibliográfica CSV',(ROOT/'data'/'matriz_bibliografica_v32.csv').read_bytes(),'matriz_bibliografica_v32.csv','text/csv')
    st.subheader('Trazabilidad bibliográfica → modelo')
    st.dataframe([{'Referencia':e['Autores']+' ('+str(e['Año'])+')','Modelo o dato':e['Ecuación o datos y unidades'],'Aplicación':e['Aplicación en Colab / artículo'],'Límite':e['Validez']} for e in data['bibliografia']],hide_index=True,use_container_width=True)
    st.subheader('Matriz de 14 correcciones')
    st.caption('Revisión V33: 8 Comprobado, 6 Documentado y 0 Pendiente. Colab y recálculo nominal documentados; no es validación experimental integral.')
    st.dataframe(data['correcciones'],hide_index=True,use_container_width=True)
    st.download_button('Descargar matriz de correcciones CSV',(ROOT/'data'/'matriz_14_correcciones_v32.csv').read_bytes(),'matriz_14_correcciones_v32.csv','text/csv')
    with st.expander('Referencias completas del artículo V33 (29)'):
        for r in data['referencias_completas']:
            st.write('['+str(r['numero'])+'] '+r['referencia'])
        st.download_button('Descargar referencias CSV',(ROOT/'data'/'referencias_completas_v32.csv').read_bytes(),'referencias_v31.csv','text/csv')
    st.caption(data['alcance'])
    st.subheader('Documentos de la entrega V33')
    for name,label,mime in [('articulo_v32.pdf','Artículo científico V33 (PDF)','application/pdf'),('matriz_v32.pdf','Matriz de correcciones (PDF)','application/pdf'),('verificacion_v32.pdf','Informe de cierre documental V33 (PDF)','application/pdf'),('resultados_v32.xlsx','Resultados V32 (Excel)','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),('colab_v32.ipynb','Colab V32 (ipynb)','application/x-ipynb+json')]:
        st.download_button(label,(ROOT/'documentos'/name).read_bytes(),'Articulo_Biodiesel_Grupo02_V33.pdf' if name=='articulo_v32.pdf' else name,mime=mime)
    st.caption('El Colab requiere el ZIP suplementario con sus DWXMZ para auditoría completa; no está embebido en esta página pública.')


elif view=='Código Python':
    st.caption('03 / FUENTE ABIERTA')
    st.title('Código Python del motor de cálculo')
    st.write('Puedes inspeccionar, copiar o descargar el modelo científico y el servidor que da servicio a la página local.')
    file=st.selectbox('Archivo',['core/pfr.py','core/economia.py','app.py'])
    content=(ROOT/file).read_text(encoding='utf-8')
    st.download_button('Descargar archivo .py',content,file_name=Path(file).name,mime='text/x-python')
    st.code(content,language='python')
else:
    st.caption('04 / BASE TEÓRICA Y ALCANCE')
    st.title('Método de cálculo')
    st.latex(r'r = k_1(T) C_{KOH} C_{TG} C_{MeOH}')
    st.latex(r'\frac{dX}{dt}=k_1 C_{KOH} C_{TG,0}(1-X)(\theta-3X)')
    st.latex(r'V=\frac{\pi D^2 L}{4}\qquad \tau=\frac{V}{Q}')
    st.write('Las predicciones Python corresponden a un PFR isotérmico, sin resistencias de transferencia de masa y con densidad aparente constante. El catalizador se trata como concentración efectiva fija.')
    st.write('Las cifras de DWSIM son estados guardados de la simulación, no una nueva ejecución del motor de destilación. El cálculo no acredita validación experimental integral ni pureza comercial del producto.')
    st.markdown('**Cinetica:** Encinar et al. (2022), Catalysts 12(2), 146. DOI [10.3390/catal12020146](https://doi.org/10.3390/catal12020146).')
