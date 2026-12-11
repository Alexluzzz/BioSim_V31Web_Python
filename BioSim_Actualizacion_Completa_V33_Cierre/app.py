"""Servidor web gratuito y local de BioSim V32 (solo biblioteca estandar).

Abrir con `python app.py` y visitar http://127.0.0.1:8765.
El modelo cinetico se ejecuta en Python al invocar /api/simular.
No contiene ni invoca el motor DWSIM.
"""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import html
import json
import mimetypes
import os
import threading
import webbrowser

from core.pfr import Entradas, simular
from core.economia import evaluar

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = ROOT / "data"
FILES = {
    "/": (WEB / "index.html", "text/html; charset=utf-8"),
    "/assets/style.css": (WEB / "style.css", "text/css; charset=utf-8"),
    "/assets/main.js": (WEB / "main.js", "text/javascript; charset=utf-8"),
    "/favicon.svg": (WEB / "favicon.svg", "image/svg+xml"),
    "/datos/perfil_DCOL1_V31.csv": (DATA / "perfil_DCOL1_V31.csv", "text/csv; charset=utf-8"),
    "/datos/auditoria_4_reflujos_nativos_v32.csv": (DATA / "auditoria_4_reflujos_nativos_v32.csv", "text/csv; charset=utf-8"),
    "/datos/barrido_reflujo.csv": (DATA / "barrido_reflujo.csv", "text/csv; charset=utf-8"),
    "/datos/matriz_bibliografica_v32.csv": (DATA / "matriz_bibliografica_v32.csv", "text/csv; charset=utf-8"),
    "/datos/matriz_14_correcciones_v32.csv": (DATA / "matriz_14_correcciones_v32.csv", "text/csv; charset=utf-8"),
    "/datos/referencias_completas_v32.csv": (DATA / "referencias_completas_v32.csv", "text/csv; charset=utf-8"),
    "/documentos/articulo_v32.pdf": (ROOT / "documentos" / "articulo_v32.pdf", "application/pdf"),
    "/documentos/Articulo_Biodiesel_Grupo02_V33.pdf": (ROOT / "documentos" / "articulo_v32.pdf", "application/pdf"),
    "/documentos/matriz_v32.pdf": (ROOT / "documentos" / "matriz_v32.pdf", "application/pdf"),
    "/documentos/anexo_convergencia_v32.pdf": (ROOT / "documentos" / "anexo_convergencia_v32.pdf", "application/pdf"),
    "/documentos/verificacion_v32.pdf": (ROOT / "documentos" / "verificacion_v32.pdf", "application/pdf"),
    "/documentos/evidencia_instalacion_v33.zip": (ROOT / "documentos" / "evidencia_instalacion_v33.zip", "application/zip"),
    "/documentos/resultados_v32.xlsx": (ROOT / "documentos" / "resultados_v32.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
    "/documentos/colab_v32.ipynb": (ROOT / "documentos" / "colab_v32.ipynb", "application/x-ipynb+json"),
}
SOURCE = {"modelo": (ROOT / "core" / "pfr.py"), "servidor": ROOT / "app.py", "economia": ROOT / "core" / "economia.py"}


class Handler(BaseHTTPRequestHandler):
    server_version = "BioSimV32/1.0"

    def _respond(self, data: bytes, content_type: str, status=200, *, download_name=None):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-cache")
        self.send_header("X-Content-Type-Options","nosniff")
        if download_name:
            self.send_header("Content-Disposition",f'attachment; filename="{download_name}"')
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            # El visitante pudo cancelar una descarga. No es un fallo del motor.
            return

    def _json(self,data,status=200):
        self._respond(json.dumps(data,ensure_ascii=False,allow_nan=False).encode("utf-8"),"application/json; charset=utf-8",status)

    def do_GET(self):
        path=self.path.split('?',1)[0]
        if path=="/api/health":
            return self._json({"ok":True,"motor":"Python","version":"V32","articulo":"V33","DWSIM_en_linea":False})
        if path=="/api/bibliografia":
            return self._respond((DATA/"bibliografia_y_matrices_v32.json").read_bytes(),"application/json; charset=utf-8")
        if path=="/api/economia/configuracion":
            return self._respond((DATA/"economia_v32.json").read_bytes(),"application/json; charset=utf-8")
        if path=="/api/equipo":
            return self._respond((DATA/"equipo_v32.json").read_bytes(),"application/json; charset=utf-8")
        if path=="/api/referencias":
            return self._respond((DATA/"referencias_dwsim_v32.json").read_bytes(),"application/json; charset=utf-8")
        if path in FILES:
            path_file,content_type=FILES[path]
            if not path_file.is_file():
                return self._json({"error":"Archivo ausente"},404)
            return self._respond(path_file.read_bytes(),content_type)
        if path.startswith("/codigo/") or path.startswith("/descargar/"):
            what=path.split('/')[-1]
            name=what.replace('.py','')
            if name not in SOURCE:
                return self._json({"error":"Archivo no permitido"},404)
            content=SOURCE[name].read_text(encoding='utf-8')
            if path.startswith("/descargar/"):
                return self._respond(content.encode('utf-8'),"text/x-python; charset=utf-8",download_name=f"biosim_{name}.py")
            page=f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Codigo Python - {name}</title><style>body{{margin:0;background:#f7f7f7;font:14px system-ui;color:#171717}}header{{background:#151515;color:#fff;padding:16px 32px}}header a{{color:#fff}}main{{max-width:1140px;margin:25px auto;padding:0 24px}}pre{{background:white;padding:22px;border:1px solid #d1d1d1;border-radius:7px;overflow:auto;font:12px/1.65 Consolas,monospace;tab-size:4}}</style><header><a href="/">← Volver a BioSim</a> &nbsp; / Código fuente: {html.escape(name)}</header><main><h1>Python · {html.escape(name)}</h1><p>Solo lectura. <a href="/descargar/{name}">Descargar archivo .py</a></p><pre>{html.escape(content)}</pre></main></html>'''
            return self._respond(page.encode('utf-8'),"text/html; charset=utf-8")
        return self._json({"error":"Ruta no disponible"},404)

    def do_POST(self):
        path=self.path.split('?',1)[0]
        if path not in ("/api/simular","/api/economia"):
            return self._json({"error":"Ruta no disponible"},404)
        try:
            length=int(self.headers.get("Content-Length",0))
            if length<=0 or length>16384:
                return self._json({"error":"Solicitud vacia o demasiado grande"},400)
            request=json.loads(self.rfile.read(length).decode('utf-8'))
            result=evaluar(request) if path=="/api/economia" else simular(Entradas.from_dict(request))
            return self._json(result)
        except (ValueError,TypeError,ArithmeticError,OverflowError) as ex:
            return self._json({"error":str(ex)},422)
        except Exception:
            self.log_error("Error no esperado durante la simulacion")
            return self._json({"error":"No se pudo ejecutar el modelo; revise la consola."},500)

    def log_message(self, format, *args):
        # No incluir argumentos completos de los usuarios en la bitacora.
        super().log_message(format,*args)


def main(argv=None):
    parser=argparse.ArgumentParser(description="BioSim V32 - servidor Python local")
    parser.add_argument("--port",type=int,default=int(os.environ.get("PORT",8765)))
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--sin-navegador",action="store_true")
    args=parser.parse_args(argv)
    server=ThreadingHTTPServer((args.host,args.port),Handler)
    url=f"http://127.0.0.1:{server.server_address[1]}"
    print(f"BioSim V32 en {url}")
    print("El servidor calcula con Python; DWSIM se muestra solo como referencia.")
    print("Presiona Ctrl+C para detenerlo.")
    if not args.sin_navegador and args.host in ('127.0.0.1','localhost'):
        threading.Timer(0.5,lambda:webbrowser.open(url)).start()
    try:
        server.serve_forever(poll_interval=0.3)
    except KeyboardInterrupt:
        print("Servidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
