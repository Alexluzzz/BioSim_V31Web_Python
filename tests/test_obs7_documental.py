from pathlib import Path
import csv, json, unittest
ROOT=Path(__file__).resolve().parents[1]
class TestObs7Documental(unittest.TestCase):
    def test_matriz_y_referencias(self):
        with (ROOT/'data/matriz_14_correcciones_v32.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f,delimiter=';'))
        data=json.loads((ROOT/'data/bibliografia_y_matrices_v32.json').read_text(encoding='utf-8'))
        self.assertEqual(len(rows),14)
        self.assertEqual(rows[6]['Estado'],'Documentado')
        self.assertEqual(rows[6]['Evidencia'],data['correcciones'][6]['Evidencia'])
        self.assertIn('0,80; 0,90; 1,00 y 1,10',rows[6]['Evidencia'])
        self.assertIn('cuatro DWXMZ',rows[6]['Evidencia'])
        self.assertEqual([x['Estado'] for x in rows].count('Pendiente'),0)
        ref=json.loads((ROOT/'data/referencias_dwsim_v32.json').read_text(encoding='utf-8'))
        self.assertEqual(len(ref['barrido']),4)
        self.assertTrue(all(x['DCOL_convergio'] and x['R1_convergencia_documentada'] for x in ref['barrido']))
        a=ref['auditoria_v32']
        self.assertTrue(all(abs(a[f'error_masico_R1_reflujo_{r}_kg_h'])<a['tolerancia_masica_R1_kg_h'] for r in ['0_80','0_90','1_00','1_10']))
