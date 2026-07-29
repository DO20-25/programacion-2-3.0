# ==========================================
# SERVIDOR WEB - FERRETERIA EL PROGRESO
# Sin Flask ni ninguna libreria externa: solo
# usa el modulo estandar http.server de Python.
#
# El "cerebro" del sistema sigue siendo
# ferreteria.py (las mismas clases POO de
# siempre). Este archivo unicamente:
#   1) sirve la pagina web (HTML/CSS/JS)
#   2) traduce peticiones HTTP en llamadas a
#      los metodos de la clase Ferreteria
# ==========================================

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from ferreteria import Ferreteria

CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_WEB = os.path.join(CARPETA_BASE, "web")
CARPETA_STATIC = os.path.join(CARPETA_BASE, "static")

# Una sola instancia del sistema POO, viva mientras corre el servidor.
sistema = Ferreteria()


def cargar_datos_iniciales():
    productos_iniciales = [
        ("P001", "Martillo de Una 16oz", "Herramientas", 250, 18,
         "Fuerte y confiable para trabajos de carpinteria y construccion.",
         "https://images.unsplash.com/photo-1515169067868-5387ec356754?auto=format&fit=crop&w=800&q=80"),
        ("P002", "Taladro Inalambrico 20V", "Electricos", 1850, 10,
         "Bateria de larga duracion y diseno ergonomico para perforar con facilidad.",
         "https://images.unsplash.com/photo-1519337265831-281ec6cc8514?auto=format&fit=crop&w=800&q=80"),
        ("P003", "Caja de Tornillos para Madera (100uds)", "Fijaciones", 120, 40,
         "Tornillos resistentes galvanizados para proyectos de carpinteria.",
         "https://images.unsplash.com/photo-1596204978043-224d0e3ed4c9?auto=format&fit=crop&w=800&q=80"),
        ("P004", "Pintura Latex Suprema Blanco (1 Galon)", "Pinturas", 480, 22,
         "Acabado mate, cobertura superior y facil aplicacion.",
         "https://images.unsplash.com/photo-1524758631624-e2822e304c36?auto=format&fit=crop&w=800&q=80"),
        ("P005", "Llave Ajustable 10 Pulgadas", "Herramientas", 320, 15,
         "Ajuste rapido y mango comodo para trabajos en plomeria y mecanica.",
         "https://images.unsplash.com/photo-1600573472124-44ab8b122d1b?auto=format&fit=crop&w=800&q=80"),
        ("P006", "Cinta Metrica 5m", "Herramientas", 95, 35,
         "Cinta resistente con cierre seguro y gancho metalico.",
         "https://images.unsplash.com/photo-1516455590571-18256e5bb9ff?auto=format&fit=crop&w=800&q=80"),
        ("P007", "Destornillador Juego 6 piezas", "Herramientas", 210, 20,
         "Incluye puntas planas y Phillips para todas tus reparaciones.",
         "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=800&q=80"),
        ("P008", "Broca para Concreto 10mm", "Electricos", 140, 25,
         "Ideal para taladros de percusion y mamposteria.",
         "https://images.unsplash.com/photo-1587825140400-0a152b9fd9f9?auto=format&fit=crop&w=800&q=80"),
        ("P009", "Guantes de Trabajo Antideslizantes", "Herramientas", 215, 30,
         "Proteccion extra para manos con agarre firme.",
         "https://images.unsplash.com/photo-1562158070-185bb3683f8d?auto=format&fit=crop&w=800&q=80"),
    ]

    for codigo, nombre, categoria, precio, stock, descripcion, imagen in productos_iniciales:
        sistema.agregar_producto(codigo, nombre, categoria, precio, stock,
                                  descripcion, imagen)

    sistema.agregar_usuario("administrador", "Admin General")
    sistema.agregar_usuario("cajero", "Cajero Turno 1")


# Tipos de archivo que sabemos servir como estaticos
TIPOS_CONTENIDO = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


class ManejadorFerreteria(BaseHTTPRequestHandler):

    # -------------------------
    # Utilidades de respuesta
    # -------------------------

    def _enviar_json(self, status, data):
        cuerpo = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _enviar_archivo(self, ruta_absoluta):
        if not os.path.isfile(ruta_absoluta):
            self._enviar_json(404, {"error": "Archivo no encontrado."})
            return

        extension = os.path.splitext(ruta_absoluta)[1]
        tipo = TIPOS_CONTENIDO.get(extension, "application/octet-stream")

        with open(ruta_absoluta, "rb") as f:
            contenido = f.read()

        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(contenido)))
        self.end_headers()
        self.wfile.write(contenido)

    def _leer_json(self):
        largo = int(self.headers.get("Content-Length", 0))
        if largo == 0:
            return {}
        crudo = self.rfile.read(largo)
        try:
            return json.loads(crudo)
        except json.JSONDecodeError:
            return {}

    # -------------------------
    # GET
    # -------------------------

    def do_GET(self):
        ruta = urlparse(self.path).path

        if ruta == "/":
            self._enviar_archivo(os.path.join(CARPETA_WEB, "index.html"))
            return

        if ruta.startswith("/static/"):
            nombre_archivo = ruta[len("/static/"):]
            # Evita salir de la carpeta static (seguridad basica)
            if ".." in nombre_archivo:
                self._enviar_json(400, {"error": "Ruta invalida."})
                return
            self._enviar_archivo(os.path.join(CARPETA_STATIC, nombre_archivo))
            return

        if ruta == "/api/productos":
            productos = sistema.mostrar_inventario()
            self._enviar_json(200, [p.to_dict() for p in productos])
            return

        if ruta.startswith("/api/productos/"):
            codigo = ruta[len("/api/productos/"):]
            producto = sistema.buscar_producto(codigo)
            if producto is None:
                self._enviar_json(404, {"error": "Producto no encontrado."})
            else:
                self._enviar_json(200, producto.to_dict())
            return

        if ruta == "/api/ventas":
            ventas, total = sistema.reporte_ventas()
            self._enviar_json(200, {
                "ventas": [v.to_dict() for v in ventas],
                "total_general": total,
            })
            return

        if ruta == "/api/usuarios":
            usuarios = sistema.mostrar_usuarios()
            self._enviar_json(200, [u.to_dict() for u in usuarios])
            return

        self._enviar_json(404, {"error": "Ruta no encontrada."})

    # -------------------------
    # POST
    # -------------------------

    def do_POST(self):
        ruta = urlparse(self.path).path
        data = self._leer_json()

        if ruta == "/api/productos":
            try:
                producto = sistema.agregar_producto(
                    codigo=str(data.get("codigo", "")).strip(),
                    nombre=str(data.get("nombre", "")).strip(),
                    categoria=str(data.get("categoria", "")).strip(),
                    precio=float(data.get("precio", 0)),
                    stock=int(data.get("stock", 0)),
                    descripcion=str(data.get("descripcion", "")).strip(),
                    imagen=str(data.get("imagen", "")).strip(),
                )
            except ValueError as e:
                self._enviar_json(400, {"error": str(e)})
                return
            except (TypeError, KeyError):
                self._enviar_json(400, {"error": "Datos invalidos."})
                return

            self._enviar_json(201, producto.to_dict())
            return

        if ruta.startswith("/api/productos/") and ruta.endswith("/entrada"):
            codigo = ruta[len("/api/productos/"):-len("/entrada")]
            try:
                cantidad = int(data.get("cantidad", 0))
                producto = sistema.entrada_inventario(codigo, cantidad)
            except ValueError as e:
                self._enviar_json(400, {"error": str(e)})
                return

            self._enviar_json(200, producto.to_dict())
            return

        if ruta == "/api/ventas":
            try:
                codigo = str(data.get("codigo", ""))
                cantidad = int(data.get("cantidad", 0))
                venta = sistema.registrar_venta(codigo, cantidad)
            except ValueError as e:
                self._enviar_json(400, {"error": str(e)})
                return

            self._enviar_json(201, venta.to_dict())
            return

        if ruta == "/api/usuarios":
            try:
                usuario = sistema.agregar_usuario(
                    tipo=str(data.get("tipo", "")),
                    nombre=str(data.get("nombre", "")).strip(),
                )
            except ValueError as e:
                self._enviar_json(400, {"error": str(e)})
                return

            self._enviar_json(201, usuario.to_dict())
            return

        self._enviar_json(404, {"error": "Ruta no encontrada."})

    # Silencia el log por defecto (opcional, mas limpio en consola)
    def log_message(self, formato, *args):
        print(f"[{self.address_string()}] {formato % args}")


def iniciar_servidor(puerto=5000):
    cargar_datos_iniciales()
    servidor = ThreadingHTTPServer(("0.0.0.0", puerto), ManejadorFerreteria)
    print(f"Servidor corriendo en http://localhost:{puerto}")
    print("Presiona CTRL+C para detenerlo.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        servidor.server_close()


if __name__ == "__main__":
    iniciar_servidor()
