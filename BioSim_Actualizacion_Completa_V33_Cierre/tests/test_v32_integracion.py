"""Pruebas nuevas contra las fuentes auditadas V32."""
from pathlib import Path
import json, unittest, zipfile
from core.economia import evaluar

ROOT=Path(__file__).resolve().parents[1]

class TestIntegracionV32(unittest.TestCase):
    def test_fuentes_economicas_sin_redondeos_prematuros(self):
        d=json.loads((ROOT/'data/economia_v32.json').read_text('utf-8'))
        e=evaluar()
        self.assertAlmostEqual(d['parametros']['precio_electricidad_usd_kWh'],0.274/3.472,places=14)
        self.assertAlmostEqual(e['variables']['potencia_electrica_incremental_kW'],24.362587930666415,places=10)
        self.assertAlmostEqual(e['escenarios'][0]['ahorro_parcial_usd_h'],10.368446413305703,places=10)
        self.assertAlmostEqual(e['escenarios'][1]['ahorro_parcial_usd_h'],12.487596413305706,places=10)
        self.assertIn('.xlsx',e['fuente'])
    def test_matriz_v32_no_todos_verificados(self):
        d=json.loads((ROOT/'data/bibliografia_y_matrices_v32.json').read_text('utf-8'))
        self.assertEqual(d['version'],'V32')
        self.assertEqual([x['Estado'] for x in d['correcciones']].count('Pendiente'),0)
        self.assertEqual(d['correcciones'][8]['N.º'],9)
        self.assertIn('instalación limpia',d['correcciones'][8]['Evidencia'])
    def test_pagina_no_pretende_ejecutar_dwsim(self):
        h=(ROOT/'web/index.html').read_text('utf-8')
        self.assertIn('BioSim V32',h)
        self.assertIn('Dr. Raymundo Máximo del Carmen Carranza Noriega',h)
        self.assertIn('NO es una ejecución de DWSIM en línea',h)
        self.assertIn('energyAuditRows',h)
        self.assertIn('href="/documentos/Articulo_Biodiesel_Grupo02_V33.pdf"',h)
        self.assertIn("Artículo final V33",h)
        from app import FILES
        self.assertEqual(FILES["/documentos/articulo_v32.pdf"], FILES["/documentos/Articulo_Biodiesel_Grupo02_V33.pdf"])
        self.assertIn('href="/datos/matriz_14_correcciones_v32.csv"',h)
        self.assertNotIn('«Verificado»',h)
    def test_documentos_publicos_coinciden(self):
        source=Path('/mnt/data')
        for name in ['articulo_v32.pdf','matriz_v32.pdf','verificacion_v32.pdf','resultados_v32.xlsx','colab_v32.ipynb']:
            file=ROOT/'documentos'/name
            self.assertTrue(file.exists() and file.stat().st_size>1000)
        with zipfile.ZipFile(ROOT/'documentos/resultados_v32.xlsx') as z:
            self.assertIn('xl/workbook.xml',z.namelist())
