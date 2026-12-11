"""Prepara el archivo de solo lectura con estados DWSIM auditados en V31."""
import csv, json
from pathlib import Path
p=Path(__file__).resolve().parent
etapas=list(csv.DictReader((p/'perfil_DCOL1_V31.csv').open(encoding='utf-8-sig',newline='')))
barrido=list(csv.DictReader((p/'barrido_reflujo.csv').open(encoding='utf-8-sig',newline='')))
ref={
 "version":"V31", "fuente":"Archivos nativos DWXMZ recibidos del grupo y capturas DWSIM 10/12/2026",
 "estado":"Estados nominales guardados, no recalculo DWSIM en navegador",
 "base":{
  "nombre":"BASE", "X_TG_pct":83.10505518671399,
  "metanol_fresco_kg_h":32.5683,
  "metanol_recuperado_kg_h":0,
  "FAME_producto_kg_h":81.55013382392836,
  "PFR_entrada_kg_h":132.5683,
  "FAME_reactor_kg_h":83.48348213386737,
  "presion_PFR_bar":2.0,
 },
 "mejorado":{
  "nombre":"MEJORADO V31", "X_TG_pct":83.10655023185487,
  "metanol_fresco_kg_h":11.3768,
  "metanol_recuperado_kg_h":21.193744344346417,
  "FAME_producto_kg_h":83.42590584974913,
  "PFR_entrada_kg_h":132.57094018493638,
  "FAME_reactor_kg_h":83.48498388010387,
  "condenser_kW":13.0263,"reboiler_kW":18.2713,
  "etapas":12,"etapa_alimentacion":6,"reflujo_nominal":1.0,
  "recuperacion_metanol_columna_pct":90.0,
  "R1_convergido_guardado":True,
  "presion_PFR_bar":2.0,"presion_columna_bar":1.0,
  "residuo_balance_columna_kg_h":0.000004589,
 },
 "barrido":[{
    "reflujo":float(row['reflujo']),
    "condensador_kW":float(row['condensador_kW_magnitud']),
    "rehervidor_kW":float(row['rehervidor_kW_magnitud']),
    "DCOL_convergio":row['DCOL_convergio']=='si',
    "R1_convergencia_documentada":row['R1_convergio_reportado']=='si',
    "reciclo_kg_h":float(row['reciclo_corriente14_kg_h']) if row['reciclo_corriente14_kg_h'] else None,
    "fuente":row['fuente']
 } for row in barrido],
 "etapas":[{
    "numero":int(row['etapa']), "temperatura_C":float(row['T_C']),
    "presion_bar":float(row['P_bar']),
    "x_metanol":float(row['x_Methanol']),
    "y_metanol":float(row['y_Methanol']),
    "x_FAME":float(row['x_Methyl_oleate']),
    "x_trioleina":float(row['x_Triolein']),
    "x_glicerol":float(row['x_Glycerol']),
 } for row in etapas],
 "avisos":[
   "La interfaz no ejecuta el motor DWSIM ni predice separacion con NRTL al cambiar entradas.",
   "El FAME calculado en Python es producto teorico del reactor; no equivale a FAME purificado.",
   "El ahorro de metanol fresco de 65.07 % corresponde al escenario nominal V31, no a un barrido de alimentaciones.",
   "R-1 solo tiene evidencia especifica para reflujo 0.90 y 1.00."
 ]
}
(p/'referencias_dwsim_v31.json').write_text(json.dumps(ref,indent=2,ensure_ascii=False),encoding='utf-8')
