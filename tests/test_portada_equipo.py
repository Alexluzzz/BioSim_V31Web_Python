import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestPortada(unittest.TestCase):
    def test_equipo_del_articulo(self):
        d=json.loads((ROOT/'data'/'equipo_v32.json').read_text(encoding='utf-8'))
        self.assertEqual(len(d['autores']),3)
        self.assertEqual(d['autores'][0],'Gilmar Alexis Avila Bejarano')
        self.assertEqual(d['autores'][1],'Flavia Valeri Pineda Castro')
        self.assertEqual(d['autores'][2],'Eferson Vidal Yauri Altamirano')
        self.assertEqual(d['asesor'],'Dr. Raymundo Máximo del Carmen Carranza Noriega')
    def test_portada_y_modulos(self):
        html=(ROOT/'web'/'index.html').read_text('utf-8')
        for section in ('portada','simulador','dwsim','economia','bibliografia','codigo','metodo'):
            self.assertIn(f'id="view-{section}"',html)
        self.assertIn('data-goto="economia"',html)
        self.assertIn('/codigo/economia',html)
    def test_bat_local(self):
        text=(ROOT/'INICIAR_EN_WINDOWS.bat').read_text('utf-8')
        self.assertIn('py -3 app.py --port 0',text)
        self.assertIn('python app.py --port 0',text)
if __name__=='__main__':unittest.main()
