"""Evaluacion economica PARCIAL del escenario nominal DWSIM V31 auditados en V32.

No calcula una planta nueva; utiliza resultados nominales guardados en DWSIM.
No representa utilidad neta, VAN, TIR, CAPEX ni viabilidad industrial.
Los precios son escenarios historicos del articulo y Excel V32.
"""
from __future__ import annotations

from pathlib import Path
import json
import math

FILE=Path(__file__).resolve().parents[1]/'data'/'economia_v32.json'
PARAM=json.loads(FILE.read_text(encoding='utf-8'))
BASE=PARAM['parametros']
DEFAULT={
    'precio_bajo_usd_kg': BASE['precio_metanol_bajo_usd_kg'],
    'precio_alto_usd_kg': BASE['precio_metanol_alto_usd_kg'],
    'tarifa_usd_kWh': BASE['precio_electricidad_usd_kWh'],
    'cop': BASE['cop_refrigeracion'],
    'eficiencia_calefaccion': PARAM['eficiencia_calefaccion_hipotesis'],
    'horas_anuales': PARAM['horas_anuales_hipotesis'],
}
RANGES={
    'precio_bajo_usd_kg':(0.01,5),
    'precio_alto_usd_kg':(0.01,5),
    'tarifa_usd_kWh':(0.001,3),
    'cop':(1,12),
    'eficiencia_calefaccion':(0.25,1),
    'horas_anuales':(0,8760),
}

def evaluar(payload:dict|None=None) -> dict:
    if payload is None:payload={}
    if not isinstance(payload,dict):raise ValueError('Se esperan parametros en formato JSON.')
    valores={}
    for key,default in DEFAULT.items():
        x=payload.get(key,default)
        if isinstance(x,bool):raise ValueError(f'{key}: valor numerico no valido.')
        try:x=float(x)
        except (TypeError,ValueError):raise ValueError(f'{key}: se necesita un numero.') from None
        lo,hi=RANGES[key]
        if not math.isfinite(x) or x<lo or x>hi:
            raise ValueError(f'{key}: debe estar entre {lo} y {hi}.')
        valores[key]=x
    if valores['precio_alto_usd_kg']<valores['precio_bajo_usd_kg']:
        raise ValueError('El precio alto de metanol debe ser mayor o igual al precio bajo.')

    delta_meth=BASE['metanol_fresco_base_kg_h']-BASE['metanol_fresco_mejorado_kg_h']
    pcalor=BASE['calor_rehervidor_kW']/valores['eficiencia_calefaccion']
    pfrio=BASE['calor_refrigeracion_kW']/valores['cop']
    pbomba=BASE['trabajo_bomba_kW']
    potencia=pcalor+pfrio+pbomba
    coste_electrico=potencia*valores['tarifa_usd_kWh']
    horas=valores['horas_anuales']
    escenarios=[]
    for name,key in [('Escenario 1 — precio bajo','precio_bajo_usd_kg'),('Escenario 2 — precio alto','precio_alto_usd_kg')]:
        precio=valores[key]
        cb=BASE['metanol_fresco_base_kg_h']*precio
        cm=BASE['metanol_fresco_mejorado_kg_h']*precio
        meoh=cb-cm
        ahorro=meoh-coste_electrico
        escenarios.append({'nombre':name,'precio_metanol_usd_kg':precio,
            'coste_metanol_base_usd_h':cb,
            'coste_metanol_mejorado_usd_h':cm,
            'ahorro_metanol_usd_h':meoh,
            'coste_electricidad_incremental_usd_h':coste_electrico,
            'ahorro_parcial_usd_h':ahorro,
            'ahorro_parcial_usd_anio':ahorro*horas})
    return {'modelo':'Escenarios parciales calculados en Python con caudales fijos de DWSIM V31 auditados en V32',
            'entradas':valores,
            'variables':{'metanol_fresco_base_kg_h':BASE['metanol_fresco_base_kg_h'],
                        'metanol_fresco_mejorado_kg_h':BASE['metanol_fresco_mejorado_kg_h'],
                        'metanol_evitable_kg_h':delta_meth,
                        'rehervidor_termico_kW':BASE['calor_rehervidor_kW'],
                        'refrigeracion_termica_kW':BASE['calor_refrigeracion_kW'],
                        'electricidad_calefaccion_kW':pcalor,
                        'electricidad_refrigeracion_kW':pfrio,
                        'electricidad_bomba_kW':pbomba,
                        'potencia_electrica_incremental_kW':potencia,
                        'coste_electricidad_incremental_usd_h':coste_electrico,
                        'precio_equilibrio_metanol_usd_kg':coste_electrico/delta_meth,
                        'ahorro_metanol_fresco_pct':delta_meth/BASE['metanol_fresco_base_kg_h']*100},
            'escenarios':escenarios,
            'fuente':PARAM['fuente'],
            'limitaciones':PARAM['limitaciones']}
