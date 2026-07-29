// ==========================================
// FRONTEND - se conecta con el backend Flask,
// que a su vez usa las clases POO de ferreteria.py
// Ya no hay datos "hardcodeados": todo viene de /api/...
// ==========================================

let inventario = [];
let carrito = [];
let categoriaSeleccionada = 'Todas';

const listaProductos = document.getElementById('lista-productos');
const buscador = document.getElementById('buscador');
const contadorCart = document.getElementById('contador-cart');
const modalCarrito = document.getElementById('modal-carrito');
const itemsCarrito = document.getElementById('items-carrito');
const totalPrecio = document.getElementById('total-precio');
const categoriasGrid = document.getElementById('categorias-grid');

// -------------------------
// CATALOGO (lee del backend real)
// -------------------------

async function cargarProductos() {
    const respuesta = await fetch('/api/productos');
    inventario = await respuesta.json();
    construirCategorias();
    mostrarProductos(inventario);
}

function construirCategorias() {
    const categorias = ['Todas', ...new Set(inventario.map(p => p.categoria))];
    categoriasGrid.innerHTML = '';
    categorias.forEach(categoria => {
        const boton = document.createElement('button');
        boton.className = 'categoria-item' + (categoria === categoriaSeleccionada ? ' categoria-activa' : '');
        boton.textContent = categoria;
        boton.dataset.categoria = categoria;
        boton.onclick = () => filtrarCategoria(categoria);
        categoriasGrid.appendChild(boton);
    });
}

function mostrarProductos(productos) {
    listaProductos.innerHTML = '';
    if (productos.length === 0) {
        listaProductos.innerHTML = '<p class="mensaje-vacio">No hay productos que coincidan con la búsqueda.</p>';
        return;
    }
    productos.forEach(producto => {
        const tarjeta = document.createElement('article');
        tarjeta.className = 'tarjeta-producto';
        tarjeta.innerHTML = `
            <img src="${producto.imagen}" alt="${producto.nombre}" class="producto-imagen">
            <div class="producto-detalle">
                <h4>${producto.nombre}</h4>
                <p>${producto.descripcion}</p>
                <p class="precio">L. ${producto.precio.toFixed(2)}</p>
                <p style="font-size:0.85rem;color:var(--gris);">Código: ${producto.codigo} · Stock: ${producto.stock}</p>
                <button class="btn-agregar" onclick="agregarAlCarrito('${producto.codigo}')" ${producto.stock <= 0 ? 'disabled' : ''}>
                    ${producto.stock <= 0 ? 'Sin stock' : 'Agregar al carrito'}
                </button>
            </div>
        `;
        listaProductos.appendChild(tarjeta);
    });
}

function filtrarProductos() {
    const texto = buscador.value.trim().toLowerCase();
    const productosFiltrados = inventario.filter(producto => {
        const coincideTexto = producto.nombre.toLowerCase().includes(texto) ||
            producto.descripcion.toLowerCase().includes(texto);
        const coincideCategoria = categoriaSeleccionada === 'Todas' || producto.categoria === categoriaSeleccionada;
        return coincideTexto && coincideCategoria;
    });
    mostrarProductos(productosFiltrados);
}

function filtrarCategoria(categoria) {
    categoriaSeleccionada = categoria;
    document.querySelectorAll('.categoria-item').forEach(boton => {
        boton.classList.toggle('categoria-activa', boton.dataset.categoria === categoria);
    });
    filtrarProductos();
}

// -------------------------
// CARRITO
// -------------------------

function agregarAlCarrito(codigo) {
    const producto = inventario.find(item => item.codigo === codigo);
    if (!producto) return;
    const existe = carrito.find(item => item.codigo === codigo);
    if (existe) {
        existe.cantidad += 1;
    } else {
        carrito.push({ ...producto, cantidad: 1 });
    }
    actualizarContador();
    mostrarCarrito();
}

function actualizarContador() {
    const totalItems = carrito.reduce((sum, item) => sum + item.cantidad, 0);
    contadorCart.textContent = totalItems;
}

function mostrarCarrito() {
    modalCarrito.style.display = 'flex';
    if (carrito.length === 0) {
        itemsCarrito.innerHTML = '<p class="mensaje-vacio">Tu carrito está vacío. Agrega productos para verlos aquí.</p>';
        totalPrecio.textContent = '0.00';
        return;
    }
    itemsCarrito.innerHTML = '';
    carrito.forEach(item => {
        const productoCarrito = document.createElement('div');
        productoCarrito.className = 'item-carrito';
        productoCarrito.innerHTML = `
            <div>
                <strong>${item.nombre}</strong>
                <p>Cantidad: ${item.cantidad}</p>
                <p>L. ${(item.precio * item.cantidad).toFixed(2)}</p>
            </div>
            <button class="item-eliminar" onclick="eliminarDelCarrito('${item.codigo}')">Eliminar</button>
        `;
        itemsCarrito.appendChild(productoCarrito);
    });
    totalPrecio.textContent = carrito.reduce((sum, item) => sum + item.precio * item.cantidad, 0).toFixed(2);
}

function cerrarCarrito() {
    modalCarrito.style.display = 'none';
}

function eliminarDelCarrito(codigo) {
    carrito = carrito.filter(item => item.codigo !== codigo);
    actualizarContador();
    mostrarCarrito();
}

// El "pedido" ahora registra ventas REALES contra el backend Python
// (una llamada a /api/ventas por cada línea del carrito), usando
// la clase Venta y su ISV del 15% definidos en ferreteria.py.
async function confirmarPedido() {
    if (carrito.length === 0) {
        alert('Tu carrito está vacío. Agrega productos antes de confirmar.');
        return;
    }

    const facturas = [];

    for (const item of carrito) {
        const respuesta = await fetch('/api/ventas', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ codigo: item.codigo, cantidad: item.cantidad })
        });
        const data = await respuesta.json();

        if (!respuesta.ok) {
            alert(`No se pudo procesar "${item.nombre}": ${data.error}`);
            continue;
        }
        facturas.push(data);
    }

    carrito = [];
    actualizarContador();
    cerrarCarrito();

    if (facturas.length > 0) {
        mostrarFactura(facturas);
        await cargarProductos(); // refresca stock real
    }
}

function mostrarFactura(facturas) {
    const modal = document.getElementById('modal-factura');
    const detalle = document.getElementById('detalle-factura');
    const totalEl = document.getElementById('factura-total');

    detalle.innerHTML = '';
    let totalGeneral = 0;

    facturas.forEach(f => {
        totalGeneral += f.total;
        const fila = document.createElement('div');
        fila.className = 'item-carrito';
        fila.innerHTML = `
            <div>
                <strong>${f.producto}</strong>
                <p>Cantidad: ${f.cantidad} · Precio U.: L. ${f.precio_unitario.toFixed(2)}</p>
                <p>Subtotal: L. ${f.subtotal.toFixed(2)} · ISV: L. ${f.impuesto.toFixed(2)}</p>
            </div>
            <strong>L. ${f.total.toFixed(2)}</strong>
        `;
        detalle.appendChild(fila);
    });

    totalEl.textContent = totalGeneral.toFixed(2);
    modal.style.display = 'flex';
}

function cerrarFactura() {
    document.getElementById('modal-factura').style.display = 'none';
}

// -------------------------
// CONTACTO
// -------------------------

function enviarMensaje(event) {
    event.preventDefault();
    const nombre = document.getElementById('nombre').value.trim();
    const email = document.getElementById('email').value.trim();
    const mensaje = document.getElementById('mensaje').value.trim();
    if (!nombre || !email || !mensaje) return;
    alert(`Gracias ${nombre}. Tu mensaje ha sido enviado.`);
    event.target.reset();
}

function toggleMenu() {
    document.querySelector('.menu-principal').classList.toggle('show');
}

// -------------------------
// PANEL DE ADMINISTRACION
// -------------------------

function abrirAdmin() {
    document.getElementById('modal-admin').style.display = 'flex';
    cambiarTabAdmin('inventario');
}

function cerrarAdmin() {
    document.getElementById('modal-admin').style.display = 'none';
}

function cambiarTabAdmin(tab) {
    document.querySelectorAll('.admin-tab').forEach(btn => {
        btn.classList.toggle('admin-tab-activa', btn.dataset.tab === tab);
    });
    document.querySelectorAll('.admin-panel').forEach(panel => {
        panel.classList.add('admin-panel-oculto');
    });
    document.getElementById(`tab-${tab}`).classList.remove('admin-panel-oculto');

    if (tab === 'inventario') cargarTablaInventario();
    if (tab === 'ventas') cargarTablaVentas();
    if (tab === 'usuarios') cargarTablaUsuarios();
}

function mostrarMensajeAdmin(id, texto, tipo) {
    const el = document.getElementById(id);
    el.textContent = texto;
    el.className = 'admin-mensaje ' + tipo;
}

// --- Inventario (usa Ferreteria.agregar_producto / entrada_inventario) ---

async function cargarTablaInventario() {
    const respuesta = await fetch('/api/productos');
    const productos = await respuesta.json();
    const tbody = document.querySelector('#tabla-inventario tbody');
    tbody.innerHTML = productos.map(p => `
        <tr>
            <td>${p.codigo}</td>
            <td>${p.nombre}</td>
            <td>${p.categoria}</td>
            <td>L. ${p.precio.toFixed(2)}</td>
            <td>${p.stock}</td>
        </tr>
    `).join('') || '<tr><td colspan="5">No hay productos registrados.</td></tr>';
}

async function agregarProducto(event) {
    event.preventDefault();
    const body = {
        codigo: document.getElementById('p-codigo').value.trim(),
        nombre: document.getElementById('p-nombre').value.trim(),
        categoria: document.getElementById('p-categoria').value.trim(),
        precio: parseFloat(document.getElementById('p-precio').value),
        stock: parseInt(document.getElementById('p-stock').value, 10),
        descripcion: document.getElementById('p-descripcion').value.trim(),
        imagen: document.getElementById('p-imagen').value.trim(),
    };

    const respuesta = await fetch('/api/productos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
    });
    const data = await respuesta.json();

    if (!respuesta.ok) {
        mostrarMensajeAdmin('p-mensaje', data.error, 'error');
        return;
    }

    mostrarMensajeAdmin('p-mensaje', `Producto "${data.nombre}" agregado correctamente.`, 'exito');
    document.getElementById('form-producto').reset();
    await cargarTablaInventario();
    await cargarProductos();
}

async function entradaInventario(event) {
    event.preventDefault();
    const codigo = document.getElementById('e-codigo').value.trim();
    const cantidad = parseInt(document.getElementById('e-cantidad').value, 10);

    const respuesta = await fetch(`/api/productos/${encodeURIComponent(codigo)}/entrada`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cantidad })
    });
    const data = await respuesta.json();

    if (!respuesta.ok) {
        mostrarMensajeAdmin('e-mensaje', data.error, 'error');
        return;
    }

    mostrarMensajeAdmin('e-mensaje', `Stock de "${data.nombre}" actualizado a ${data.stock}.`, 'exito');
    document.getElementById('form-entrada').reset();
    await cargarTablaInventario();
    await cargarProductos();
}

// --- Ventas (usa Ferreteria.reporte_ventas) ---

async function cargarTablaVentas() {
    const respuesta = await fetch('/api/ventas');
    const data = await respuesta.json();
    const tbody = document.querySelector('#tabla-ventas tbody');
    tbody.innerHTML = data.ventas.map(v => `
        <tr>
            <td>${v.producto}</td>
            <td>${v.cantidad}</td>
            <td>L. ${v.subtotal.toFixed(2)}</td>
            <td>L. ${v.impuesto.toFixed(2)}</td>
            <td>L. ${v.total.toFixed(2)}</td>
        </tr>
    `).join('') || '<tr><td colspan="5">No existen ventas registradas.</td></tr>';
    document.getElementById('ventas-total').textContent = data.total_general.toFixed(2);
}

// --- Usuarios (usa Ferreteria.agregar_usuario / mostrar_usuarios) ---

async function cargarTablaUsuarios() {
    const respuesta = await fetch('/api/usuarios');
    const usuarios = await respuesta.json();
    const tbody = document.querySelector('#tabla-usuarios tbody');
    tbody.innerHTML = usuarios.map(u => `
        <tr><td>${u.nombre}</td><td>${u.tipo}</td></tr>
    `).join('') || '<tr><td colspan="2">No hay usuarios registrados.</td></tr>';
}

async function agregarUsuario(event) {
    event.preventDefault();
    const body = {
        tipo: document.getElementById('u-tipo').value,
        nombre: document.getElementById('u-nombre').value.trim(),
    };

    const respuesta = await fetch('/api/usuarios', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
    });
    const data = await respuesta.json();

    if (!respuesta.ok) {
        mostrarMensajeAdmin('u-mensaje', data.error, 'error');
        return;
    }

    mostrarMensajeAdmin('u-mensaje', `${data.tipo} "${data.nombre}" registrado correctamente.`, 'exito');
    document.getElementById('form-usuario').reset();
    await cargarTablaUsuarios();
}

// -------------------------
// INICIO
// -------------------------

cargarProductos();
