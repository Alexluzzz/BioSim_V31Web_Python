"""Pruebas reproducibles BioSim V31; ejecutar: python -m unittest discover -s tests -v"""
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from core.pfr import Entradas, simular, x_analitica, C_KOH_NOM


class PruebasReactor(unittest.TestCase):
    def test_nominal_v31(self):
        d=simular(Entradas())
        self.assertAlmostEqual(d['variables']['volumen_L'],12.91775,places=7)
        self.assertAlmostEqual(d['variables']['tiempo_espacial_min'],4.99987253331,places=8)
        self.assertAlmostEqual(d['resultados']['conversion_pct'],83.20796676,places=5)

    def test_analitica_vs_rk45(self):
        d=simular(Entradas())
        self.assertLess(d['resultados']['error_RK45_analitica_pp'],1e-7)
        self.assertAlmostEqual(d['resultados']['conversion_pct'],d['resultados']['conversion_analitica_pct'],places=8)

    def test_balance_masa(self):
        for params in [dict(),dict(trioleina_kg_h=123.5,metanol_kg_h=37.7),dict(trioleina_kg_h=200,metanol_kg_h=4),dict(longitud_m=5.5)]:
            d=simular(Entradas.from_dict(params))
            self.assertLess(abs(d['resultados']['residuo_masa_kg_h']),1e-7)
            self.assertLessEqual(d['resultados']['conversion_pct'],d['resultados']['limite_conversion_pct']+1e-8)
            self.assertGreaterEqual(d['resultados']['conversion_pct'],0)

    def test_temperatura_sube_conversion(self):
        a=simular(Entradas.from_dict({'temperatura_C':45}))
        b=simular(Entradas.from_dict({'temperatura_C':65}))
        self.assertGreater(b['resultados']['conversion_pct'],a['resultados']['conversion_pct'])

    def test_dimensiones_cambian_conversion(self):
        a=simular(Entradas.from_dict({'longitud_m':1.2}))
        b=simular(Entradas.from_dict({'longitud_m':3.0}))
        self.assertGreater(b['resultados']['conversion_pct'],a['resultados']['conversion_pct'])
        self.assertGreater(b['variables']['volumen_L'],a['variables']['volumen_L'])

    def test_tabla_solo_55(self):
        self.assertRaises(ValueError,Entradas.from_dict,{'temperatura_C':50,'modelo':'tabulada55'})
        a=simular(Entradas.from_dict({'modelo':'tabulada55'}))
        self.assertAlmostEqual(a['resultados']['conversion_pct'],78.2044,places=3)

    def test_meoh_subestequiometrico(self):
        d=simular(Entradas.from_dict({'trioleina_kg_h':100,'metanol_kg_h':3.0}))
        self.assertLess(d['variables']['theta_meoh_tg'],3)
        self.assertLessEqual(d['resultados']['conversion_pct'],d['resultados']['limite_conversion_pct']+1e-9)
        self.assertTrue(any('subestequiometrico' in a for a in d['avisos']))

    def test_no_dwsim_en_linea(self):
        d=json.loads((ROOT/'data/referencias_dwsim_v32.json').read_text(encoding='utf-8'))
        self.assertAlmostEqual(d['base']['X_TG_pct'],83.10505518671399)
        self.assertAlmostEqual(d['mejorado']['X_TG_pct'],83.10655023185487)
        self.assertEqual(len(d['etapas']),12)
        self.assertEqual(len(d['barrido']),4)
        self.assertAlmostEqual(d['auditoria_v32']['error_masico_R1_reflujo_1_00_kg_h'],0.000395841)
        self.assertAlmostEqual(d['auditoria_v32']['error_masico_R1_reflujo_0_90_kg_h'],0.0000682412)
        self.assertIn('NO se recalcula DWSIM',d['estado'])

    def test_entrada_invalida(self):
        for kw in [{'diametro_mm':0},{'metanol_kg_h':-5},{'trioleina_kg_h':float('nan')},{'modelo':'fake'}]:
            self.assertRaises(ValueError,Entradas.from_dict,kw)

    def test_solucion_theta_igual_tres(self):
        self.assertAlmostEqual(x_analitica(3,0.5,2),3/(1+3),places=12)


if __name__=='__main__':unittest.main()
