import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from core.economia import evaluar, DEFAULT

class TestEconomic(unittest.TestCase):
    def test_nominal_matches_excel(self):
        res=evaluar()
        self.assertAlmostEqual(res['variables']['metanol_evitable_kg_h'],21.1915,places=6)
        self.assertAlmostEqual(res['variables']['potencia_electrica_incremental_kW'],24.362587930666415,places=8)
        self.assertAlmostEqual(res['variables']['coste_electricidad_incremental_usd_h'],1.9226235866942976,places=8)
        self.assertAlmostEqual(res['escenarios'][0]['ahorro_parcial_usd_h'],10.368446413305703,places=8)
        self.assertAlmostEqual(res['escenarios'][1]['ahorro_parcial_usd_h'],12.487596413305706,places=8)

    def test_custom_prices_are_scenarios(self):
        r=evaluar({'precio_bajo_usd_kg':0.65,'precio_alto_usd_kg':0.9,'horas_anuales':7000})
        self.assertGreater(r['escenarios'][1]['ahorro_parcial_usd_h'],r['escenarios'][0]['ahorro_parcial_usd_h'])
        self.assertAlmostEqual(r['escenarios'][1]['ahorro_parcial_usd_anio'],r['escenarios'][1]['ahorro_parcial_usd_h']*7000)

    def test_cop_and_efficiency_increase_power_as_expected(self):
        lower=evaluar({'cop':2,'eficiencia_calefaccion':0.8})
        ref=evaluar()
        self.assertGreater(lower['variables']['potencia_electrica_incremental_kW'],ref['variables']['potencia_electrica_incremental_kW'])

    def test_bad_inputs(self):
        for v in [{'cop':0},{'precio_bajo_usd_kg':float('nan')},{'horas_anuales':9000},{'precio_bajo_usd_kg':3,'precio_alto_usd_kg':2}]:
            with self.assertRaises(ValueError):evaluar(v)

    def test_matices_are_based_on_source_files(self):
        d=json.loads((ROOT/'data'/'bibliografia_y_matrices_v32.json').read_text('utf-8'))
        self.assertEqual(len(d['bibliografia']),7)
        self.assertEqual(len(d['correcciones']),14)
        self.assertEqual(len(d['referencias_completas']),29)
        self.assertTrue(all(b['enlace'].startswith('https://doi.org/') for b in d['bibliografia']))
        self.assertEqual({s: sum(x['Estado']==s for x in d['correcciones']) for s in ['Comprobado','Documentado','Pendiente']}, {'Comprobado':7,'Documentado':6,'Pendiente':1})

if __name__=='__main__':unittest.main()
