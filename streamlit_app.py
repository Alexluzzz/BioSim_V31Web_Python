"""BioSim V31 para Streamlit Community Cloud (interfaz alternativa gratuita).

La aplicacion de escritorio con diseño propio esta en app.py y web/.
Ambas reutilizan exactamente el motor core/pfr.py.
"""
from pathlib import Path
import json
import csv
import io

import streamlit as st

from core.pfr import Entradas, simular, DIAMETRO_NOM_MM, LONGITUD_NOM_M

ROOT = Path(__file__).resolve().parent
REF = json.loads((ROOT / 'data' / 'referencias_dwsim_v31.json').read_text(encoding='utf-8'))

st.set_page_config(page_title='BioSim V31 · Biodiésel',page_icon='⚗',layout='wide',initial_sidebar_state='expanded')
st.markdown("""
<style>
  .stApp{background:#f7f7f6;color:#141414}
  .block-container{max-width:1290px;padding-top:2rem}
  h1,h2,h3{letter-spacing:-.04em;color:#141414}
  [data-testid="stMetric"]{background:white;border:1px solid #ddd;border-radius:8px;padding:15px}
  [data-testid="stSidebar"]{border-right:1px solid #ddd}
</style>
""",unsafe_allow_html=True)

st.sidebar.markdown('## BioSim V31')
st.sidebar.caption('Laboratorio digital · UNAC / Grupo 02')
view=st.sidebar.radio('Navegación',['Reactor PFR','Resultados DWSIM','Código Python','Método y límites'])
st.sidebar.divider()
st.sidebar.caption('Modelo cinético calculado con Python. Los datos DWSIM son estados guardados; no hay motor DWSIM en la web.')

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
    st.subheader('Comparación de proceso')
    st.table([{'Indicador':n,'BASE':b.get(k),'MEJORADO V31':m.get(k)} for n,k in [('Conversión TG (%)','X_TG_pct'),('Metanol fresco (kg/h)','metanol_fresco_kg_h'),('Metanol recuperado (kg/h)','metanol_recuperado_kg_h'),('FAME en producto (kg/h)','FAME_producto_kg_h'),('FAME generado en PFR (kg/h)','FAME_reactor_kg_h')]])
    c1,c2=st.columns(2)
    with c1:
        st.subheader('Cargas de DCOL-1 frente al reflujo')
        st.line_chart(REF['barrido'],x='reflujo',y=['condensador_kW','rehervidor_kW'])
        st.caption('Magnitudes absolutas de kW. R-1 verificado específicamente para reflujo 0,9 y 1,0.')
    with c2:
        st.subheader('Temperatura por etapa')
        st.line_chart(REF['etapas'],x='numero',y='temperatura_C',x_label='Etapa',y_label='T (°C)')
        st.caption('DCOL-1: 12 etapas, alimentación en etapa 6, presión 1 bar, condensador total.')

elif view=='Código Python':
    st.caption('03 / FUENTE ABIERTA')
    st.title('Código Python del motor de cálculo')
    st.write('Puedes inspeccionar, copiar o descargar el modelo científico y el servidor que da servicio a la página local.')
    file=st.selectbox('Archivo',['core/pfr.py','app.py'])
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
