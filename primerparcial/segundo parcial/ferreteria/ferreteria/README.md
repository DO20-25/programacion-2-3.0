# Ferretería El Progreso — Sistema integrado (SIN Flask)

Esta versión une el programa Python (POO) con la página web usando
**únicamente la librería estándar de Python** — no necesitas instalar nada
con `pip`, ni Flask ni ninguna otra cosa.

- `ferreteria.py` — el mismo programa POO de siempre (clases `Producto`,
  `Usuario`, `Administrador`, `Cajero`, `Venta`, `Ferreteria`). Aquí sigue
  viviendo toda la lógica y los datos del sistema.
- `server.py` — un servidor web hecho con el módulo `http.server` que ya
  viene incluido en Python. Su único trabajo es:
  1. Servir la página (`web/index.html`, `static/styles.css`, `static/script.js`)
  2. Traducir las peticiones del navegador en llamadas a los métodos de
     `Ferreteria` (`agregar_producto`, `registrar_venta`, `agregar_usuario`, etc.)
- `web/index.html`, `static/styles.css`, `static/script.js` — la interfaz
  visual, igual que en la versión anterior; el JavaScript no cambió, sigue
  hablando con las mismas rutas `/api/...`.

## Cómo ejecutarlo

No necesitas instalar nada. Solo necesitas Python 3.

```bash
python server.py
```

Y abres en el navegador:

```
http://localhost:5000
```

Para detenerlo, presiona `CTRL+C` en la terminal.

El programa también sigue funcionando solo por consola, sin servidor:
```bash
python ferreteria.py
```

## Qué encontrarás en la web

- **Catálogo público** con buscador y filtro por categoría, leído del
  inventario real (objetos `Producto` de Python).
- **Carrito de compras**: al confirmar el pedido se registran ventas reales
  (`Venta`, con ISV del 15%), se descuenta el stock, y se muestra la
  factura generada por el sistema.
- **Panel de administración** (botón "⚙️ Administración"):
  - **Inventario**: agregar productos y hacer entradas de inventario.
  - **Ventas**: reporte de ventas y total vendido.
  - **Usuarios**: registrar Administradores/Cajeros y verlos listados.

## Estructura de archivos

```
ferreteria_sinflask/
├── server.py            # Servidor con http.server (sin librerias externas)
├── ferreteria.py         # Logica POO original (Producto, Usuario, Venta, Ferreteria)
├── web/
│   └── index.html        # Interfaz web
├── static/
│   ├── styles.css
│   └── script.js         # Llama a /api/... (igual que antes)
└── README.md
```

## ¿Por qué funciona sin instalar nada?

`http.server` es un módulo que viene incluido en toda instalación de Python,
igual que `json` u `os`. `server.py` crea una clase que recibe cada petición
HTTP (GET o POST), y según la ruta (`/`, `/api/productos`, `/api/ventas`,
etc.) llama al método correspondiente de la instancia `Ferreteria`, convierte
el resultado a JSON y lo envía de vuelta al navegador. Es exactamente lo
mismo que hacía Flask, solo que aquí el "enrutamiento" está escrito a mano
en vez de usar decoradores como `@app.route(...)`.
