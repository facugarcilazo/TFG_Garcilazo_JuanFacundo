/*
 * Maipú Ahorra - Versión web estática (GitHub Pages)
 * Misma lógica de negocio que la app Flask, ejecutada en el navegador.
 * Persistencia: Firebase Realtime Database (mismo nodo que usa Flask: /maipu_ahorra_bd).
 * Seguridad: hashing PBKDF2-SHA256 (compatible con Werkzeug), roles, aislamiento por mercado,
 * escape de HTML y cupones de uso único.
 */
const URL_FIREBASE = 'https://maipu-ahorra-default-rtdb.firebaseio.com/maipu_ahorra_bd.json';
const TABLAS = ['usuarios', 'mercados', 'productos', 'precios_mercado', 'listas_compras', 'items_lista_compras', 'codigos_descuento', 'rendiciones_donacion'];

let bd = {};
let usuarioActual = null;
let lectorQr = null;

// ---------- Utilidades ----------
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const dinero = (n) => '$' + Number(n || 0).toFixed(2);
const ahora = () => new Date().toISOString();
const fecha = (iso) => { const d = new Date(iso); return isNaN(d) ? '' : d.toLocaleString('es-AR', { dateStyle: 'short', timeStyle: 'short' }); };
const nuevoId = (tabla) => (bd[tabla].reduce((m, x) => Math.max(m, x.id), 0) + 1);

function aviso(texto, tipo = 'success') {
    const caja = document.getElementById('mensajes');
    const div = document.createElement('div');
    div.className = 'alert alert-' + tipo;
    div.textContent = texto;
    caja.appendChild(div);
    setTimeout(() => div.remove(), 5000);
}

function ir(ruta) { location.hash = ruta; }

// ---------- Persistencia (Firebase) ----------
async function cargarBd() {
    const resp = await fetch(URL_FIREBASE, { cache: 'no-store' });
    const datos = (await resp.json()) || {};
    TABLAS.forEach((t) => { bd[t] = Object.values(datos[t] || {}).filter(Boolean); });
}

async function guardarBd() {
    const carga = { actualizado_en: ahora() };
    TABLAS.forEach((t) => { carga[t] = bd[t]; });
    await fetch(URL_FIREBASE, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(carga) });
}

// ---------- Criptografía (compatible con Werkzeug pbkdf2:sha256) ----------
async function pbkdf2Hex(contrasena, sal, iteraciones) {
    const enc = new TextEncoder();
    const llave = await crypto.subtle.importKey('raw', enc.encode(contrasena), 'PBKDF2', false, ['deriveBits']);
    const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(sal), iterations: iteraciones }, llave, 256);
    return [...new Uint8Array(bits)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function verificarContrasena(guardada, ingresada) {
    const [metodo, resto] = guardada.split('$').length === 3 ? [guardada.split('$')[0], guardada.split('$').slice(1)] : [null, null];
    if (!metodo) return false;
    const [, , iter] = metodo.split(':');
    const [sal, hash] = resto;
    return (await pbkdf2Hex(ingresada, sal, parseInt(iter, 10))) === hash;
}

async function hashearContrasena(contrasena) {
    const letras = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    const azar = crypto.getRandomValues(new Uint8Array(16));
    const sal = [...azar].map((b) => letras[b % letras.length]).join('');
    return `pbkdf2:sha256:600000$${sal}$${await pbkdf2Hex(contrasena, sal, 600000)}`;
}

// ---------- Sesión ----------
function cargarSesion() {
    const id = parseInt(localStorage.getItem('sesion_id') || sessionStorage.getItem('sesion_id'), 10);
    usuarioActual = bd.usuarios.find((u) => u.id === id) || null;
}
function cerrarSesion() {
    localStorage.removeItem('sesion_id'); sessionStorage.removeItem('sesion_id');
    usuarioActual = null; aviso('Sesión cerrada exitosamente.'); ir('/');
}
const miMercado = () => bd.mercados.find((m) => m.usuario_id === usuarioActual.id);
const exigirRol = (rol) => { if (!usuarioActual || usuarioActual.rol !== rol) { ir(usuarioActual ? '/' : '/login'); return false; } return true; };
const producto = (id) => bd.productos.find((p) => p.id === id);

function navegacion() {
    const nav = document.getElementById('enlaces-navegacion');
    if (usuarioActual) {
        const panel = usuarioActual.rol === 'mercado' ? '<a href="#/mercado" class="btn-outline">Panel Mercado</a>' : '<a href="#/cliente" class="btn-outline">Mi Panel</a>';
        nav.innerHTML = `${panel}<a href="#/perfil" class="btn-outline">Mi Perfil</a><a href="#" id="salir" class="btn-outline">Salir</a>`;
        document.getElementById('salir').onclick = (e) => { e.preventDefault(); cerrarSesion(); };
    } else {
        nav.innerHTML = '<a href="#/login" class="btn-outline">Ingresar</a><a href="#/registro" class="btn-primary">Registrarse</a>';
    }
}

// ---------- Lógica del comparador de canasta completa ----------
function totalesPorMercado(lista) {
    const items = bd.items_lista_compras.filter((i) => i.lista_id === lista.id);
    const totales = [];
    bd.mercados.forEach((mercado) => {
        let total = 0; let tieneTodos = true;
        for (const item of items) {
            const pm = bd.precios_mercado.find((p) => p.mercado_id === mercado.id && p.producto_id === item.producto_id);
            if (pm) total += pm.precio * item.cantidad; else { tieneTodos = false; break; }
        }
        if (tieneTodos) totales.push({ mercado_id: mercado.id, nombre_mercado: mercado.nombre, total });
    });
    return totales.sort((a, b) => a.total - b.total);
}

function listaActiva() {
    const mias = bd.listas_compras.filter((l) => l.usuario_id === usuarioActual.id).sort((a, b) => b.id - a.id);
    return mias[0] || null;
}
const listaTieneCodigo = (l) => bd.codigos_descuento.some((c) => c.lista_id === l.id);

// ---------- Vistas ----------
const vistas = {};

vistas.inicio = () => {
    const esMercado = usuarioActual && usuarioActual.rol === 'mercado';
    const esCliente = usuarioActual && usuarioActual.rol === 'cliente';
    const btnCliente = esCliente ? '<a href="#/cliente" class="btn-primary" style="display:inline-block;">Ir a Mi Panel</a>'
        : usuarioActual ? '<a href="#" onclick="alert(\'Ya tienes una sesión abierta como mercado. Cierra sesión para entrar como cliente.\'); return false;" class="btn-primary" style="display:inline-block;">Empieza a Ahorrar</a>'
            : '<a href="#/login" class="btn-primary" style="display:inline-block;">Iniciar Sesión</a>';
    const btnMercado = esMercado ? `<div style="display:flex;flex-direction:column;gap:.75rem;align-items:center;">
        <a href="#/mercado" class="btn-outline" style="display:inline-block;width:100%;box-sizing:border-box;">Ir a Mi Panel de Mercado</a>
        <a href="#/escanear" class="btn-primary" style="display:inline-block;width:100%;box-sizing:border-box;">Escanear Código de Comprador</a></div>`
        : usuarioActual ? '<a href="#" onclick="alert(\'Ya tienes una sesión abierta como cliente. Cierra sesión para registrar un mercado.\'); return false;" class="btn-outline" style="display:inline-block;">Empezar a Administrar o Registrate</a>'
            : '<a href="#/login" class="btn-outline" style="display:inline-block;">Iniciar Sesión</a>';
    return `<div class="hero fade-in" style="text-align:center;margin-top:5vh;">
        <div style="margin-bottom:2rem;"><img src="static/imagenes/logo.png" alt="Maipú Ahorra Logo" style="max-width:250px;border-radius:50%;box-shadow:0 0 30px rgba(0,243,255,.4),0 0 50px rgba(255,42,75,.2);"></div>
        <h1 style="font-size:3.5rem;margin-bottom:1rem;">Compara para ahorrar <br><span class="neon-text-alt">Dinero y tiempo</span></h1>
        <p style="font-size:1.2rem;max-width:600px;margin:0 auto 3rem;">Encontrá los mejores precios en Maipú. Arma tu lista de compras, compara entre supermercados y genera descuentos exclusivos.</p>
        <div style="display:flex;justify-content:center;gap:2rem;flex-wrap:wrap;">
            <div class="card" style="max-width:350px;"><h3 class="neon-text">Para Compradores</h3><p>Busca productos, crea listas de compras y descubre qué mercado te conviene más. ¡Obtené descuentos!</p><br>${btnCliente}</div>
            <div class="card" style="max-width:350px;"><h3 class="neon-text">Para Mercados</h3><p>Subí tu catálogo, actualizá precios y atraé a más clientes de la ciudad mostrando tus promociones.</p><br>${btnMercado}</div>
        </div></div>`;
};

vistas.login = () => `<div class="card fade-in" style="max-width:400px;margin:5vh auto;">
    <h2 class="neon-text" style="text-align:center;margin-bottom:2rem;">Ingreso</h2>
    <form id="form-login">
        <div class="form-group"><label>Correo Electrónico</label><input type="email" name="correo" class="form-control" required placeholder="tu@correo.com"></div>
        <div class="form-group"><label>Contraseña</label><input type="password" name="contrasena" class="form-control" required placeholder="********"></div>
        <div class="form-group" style="display:flex;align-items:center;gap:.5rem;"><input type="checkbox" name="recordar" style="width:auto;"><label style="margin:0;font-size:.9rem;">Recordarme</label></div>
        <button type="submit" class="btn-primary" style="width:100%;margin-top:1rem;">Iniciar Sesión</button>
    </form>
    <p style="text-align:center;margin-top:1.5rem;font-size:.9rem;line-height:1.8;">¿No tienes cuenta?<br><a href="#/registro">Registrarse como Comprador</a><br><a href="#/registro?tipo=mercado" style="color:var(--rosa-neon);">Registrar un Mercado Local</a></p></div>`;

vistas.registro = (p) => {
    const mercado = p.get('tipo') === 'mercado';
    return `<div class="card fade-in" style="max-width:500px;margin:5vh auto;">
    <h2 class="neon-text" style="text-align:center;margin-bottom:2rem;">Registro de ${mercado ? 'Mercado' : 'Usuario'}</h2>
    <form id="form-registro" data-rol="${mercado ? 'mercado' : 'cliente'}">
        <div class="form-group"><label>Nombre de Usuario</label><input type="text" name="nombre_usuario" class="form-control" required placeholder="Elige un usuario"></div>
        <div class="form-group"><label>Correo Electrónico</label><input type="email" name="correo" class="form-control" required placeholder="tu@correo.com"></div>
        <div class="form-group"><label>Contraseña</label><input type="password" name="contrasena" class="form-control" required minlength="8" placeholder="Mínimo 8 caracteres"></div>
        ${mercado ? `<div style="border-top:1px solid var(--azul-neon-oscuro);margin:2rem 0;padding-top:1rem;"><h4 class="neon-text">Datos del Mercado</h4>
        <div class="form-group"><label>Nombre del Mercado</label><input type="text" name="nombre_mercado" class="form-control" required placeholder="Supermercado Ejemplo"></div>
        <div class="form-group"><label>Dirección Física</label><input type="text" name="direccion" class="form-control" required placeholder="Calle Falsa 123"></div></div>` : ''}
        <button type="submit" class="btn-primary" style="width:100%;margin-top:1rem;">Registrar Cuenta</button>
    </form>
    <p style="text-align:center;margin-top:1.5rem;font-size:.9rem;">¿Ya tienes cuenta? <a href="#/login">Inicia Sesión</a></p>
    <p style="text-align:center;font-size:.9rem;">${mercado ? '¿Eres comprador? <a href="#/registro">Regístrate aquí</a>' : '¿Eres un mercado? <a href="#/registro?tipo=mercado">Regístrate aquí</a>'}</p></div>`;
};

vistas.perfil = () => {
    if (!usuarioActual) { ir('/login'); return ''; }
    return `<div class="card fade-in" style="max-width:500px;margin:3rem auto;padding:2rem;">
    <h2 class="neon-text" style="text-align:center;margin-bottom:2rem;">Editar Perfil</h2>
    <form id="form-perfil">
        <div class="form-group"><label>Nombre de Usuario</label><input type="text" name="nombre_usuario" class="form-control" value="${esc(usuarioActual.nombre_usuario)}" required></div>
        <div class="form-group"><label>Correo Electrónico</label><input type="email" name="correo" class="form-control" value="${esc(usuarioActual.correo)}" required></div>
        <div class="form-group"><label>Nueva Contraseña <span style="font-size:.8rem;color:#888;">(Dejar en blanco para no cambiar)</span></label><input type="password" name="contrasena" class="form-control" placeholder="Escribe una nueva contraseña si deseas cambiarla"></div>
        <div style="display:flex;gap:1rem;"><a href="#/${usuarioActual.rol === 'mercado' ? 'mercado' : 'cliente'}" class="btn-outline" style="text-align:center;flex:1;">Cancelar</a><button type="submit" class="btn-primary" style="flex:1;">Guardar Cambios</button></div>
    </form></div>`;
};

vistas.cliente = () => {
    if (!exigirRol('cliente')) return '';
    const mes = new Date().getMonth();
    let ahorro = 0, donado = 0, km = 0, tiempo = 0;
    bd.codigos_descuento.filter((c) => c.usuario_id === usuarioActual.id && new Date(c.fecha_creacion).getMonth() === mes).forEach((c) => {
        ahorro += c.monto_ahorro; donado += c.monto_donacion; km += 5; tiempo += 30;
    });
    return `<div class="card fade-in" style="margin:2rem auto;max-width:800px;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2rem;"><h2 class="neon-text" style="font-size:2.5rem;margin:0;">Hola, ${esc(usuarioActual.nombre_usuario)}</h2><a href="#/perfil" class="btn-outline" style="font-size:.9rem;">Editar Perfil</a></div>
    <div style="background:rgba(31,40,51,.6);padding:2rem;border-radius:12px;border:1px solid var(--azul-neon);margin-bottom:3rem;">
        <h3 style="text-align:center;margin-bottom:1.5rem;">Tus Estadísticas del Mes</h3>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1.5rem;text-align:center;">
            <div style="padding:1rem;border-radius:8px;background:rgba(0,0,0,.3);"><div style="font-size:2rem;color:#4CAF50;font-weight:bold;">${dinero(ahorro)}</div><div style="font-size:.9rem;">Ahorro en el mes</div></div>
            <div style="padding:1rem;border-radius:8px;background:rgba(0,0,0,.3);"><div style="font-size:2rem;color:var(--azul-neon);font-weight:bold;">${tiempo} min</div><div style="font-size:.9rem;">Tiempo ahorrado</div><div style="font-size:.75rem;color:#888;">(equivale a ${km} km)</div></div>
            <div style="padding:1rem;border-radius:8px;background:rgba(0,0,0,.3);"><div style="font-size:2rem;color:#ffeb3b;font-weight:bold;">${dinero(donado)}</div><div style="font-size:.9rem;">Total donado</div></div>
        </div></div>
    <div style="text-align:center;display:flex;flex-direction:column;align-items:center;gap:1.5rem;">
        <a href="#/tienda" class="btn-primary" style="font-size:1.2rem;padding:1rem 3rem;">Realizar nueva compra</a>
        <a href="#/pedidos" class="btn-outline" style="font-size:.9rem;padding:.5rem 1.5rem;">Ver pedidos anteriores</a></div></div>`;
};

vistas.tienda = (p) => {
    if (!exigirRol('cliente')) return '';
    const consulta = (p.get('consulta') || '').toLowerCase();
    const productos = bd.productos.filter((x) => !consulta || x.nombre.toLowerCase().includes(consulta) || x.categoria.toLowerCase().includes(consulta));
    let lista = listaActiva();
    const items = lista && !listaTieneCodigo(lista) ? bd.items_lista_compras.filter((i) => i.lista_id === lista.id) : [];
    const totales = items.length ? totalesPorMercado(lista) : [];
    const tarjetas = productos.map((x) => `<div class="card" style="padding:1rem;text-align:center;border-color:var(--azul-neon-oscuro);">
        ${x.url_imagen ? `<img src="${esc(x.url_imagen.startsWith('data:') ? x.url_imagen : 'static/' + x.url_imagen)}" alt="${esc(x.nombre)}" style="width:100%;height:120px;object-fit:cover;margin-bottom:.5rem;border-radius:8px;">` : ''}
        <h4 style="margin-bottom:.5rem;font-size:1.1rem;">${esc(x.nombre)}</h4><p style="font-size:.9rem;margin-bottom:1rem;">${esc(x.categoria)}</p>
        <form class="form-agregar" data-id="${x.id}" style="display:flex;flex-direction:column;align-items:center;gap:.5rem;">
            <div style="display:flex;align-items:center;gap:.5rem;"><button type="button" class="btn-outline menos" style="padding:.2rem .7rem;border-radius:4px;">-</button>
            <input type="number" name="cantidad" value="1" min="1" readonly style="width:45px;text-align:center;background:rgba(31,40,51,.7);border:1px solid var(--azul-neon);color:#fff;border-radius:4px;padding:.2rem;">
            <button type="button" class="btn-outline mas" style="padding:.2rem .6rem;border-radius:4px;">+</button></div>
            <button type="submit" class="btn-outline" style="width:100%;font-size:.9rem;">Agregar a Lista</button></form></div>`).join('');
    const filas = items.map((i) => `<li style="display:flex;justify-content:space-between;padding:.5rem 0;border-bottom:1px solid rgba(102,252,241,.2);"><span>${i.cantidad}x ${esc(producto(i.producto_id)?.nombre)}</span><button class="quitar" data-id="${i.id}" style="background:none;border:none;color:#ff6b6b;cursor:pointer;">&times;</button></li>`).join('');
    let comparacion = '';
    if (items.length) {
        if (totales.length) {
            const dif = totales[totales.length - 1].total - totales[0].total;
            comparacion = `<div style="background:rgba(102,252,241,.1);border:1px solid var(--azul-neon);border-radius:8px;padding:1rem;margin-bottom:1.5rem;text-align:center;">
            <h4 style="color:var(--azul-neon);text-transform:uppercase;letter-spacing:1px;">⭐ Mejor Opción ⭐</h4>
            <p style="font-size:1.1rem;">Te recomendamos comprar en <strong class="neon-text">${esc(totales[0].nombre_mercado)}</strong></p>
            <p style="font-size:.9rem;">Total de tu lista: <strong style="color:white;">${dinero(totales[0].total)}</strong></p>
            ${totales.length > 1 && dif > 0 ? `<p style="font-size:.85rem;color:#4CAF50;font-weight:bold;">¡Ahorras ${dinero(dif)} comparado con el mercado más caro!</p>` : ''}</div>
            <details style="margin-bottom:1.5rem;font-size:.9rem;"><summary style="cursor:pointer;">Ver comparación con otros mercados</summary><div style="margin-top:.5rem;padding:.5rem;background:rgba(0,0,0,.2);border-radius:4px;">
            ${totales.map((t, n) => `<div style="display:flex;justify-content:space-between;margin-bottom:.5rem;"><span>${esc(t.nombre_mercado)}</span><span class="${n === 0 ? 'neon-text' : ''}" style="font-weight:bold;">${dinero(t.total)}</span></div>`).join('')}</div></details>`;
        } else comparacion = '<p style="margin-bottom:1.5rem;font-size:.9rem;">Aún no hay suficientes datos de precios para comparar todos tus productos en los mercados disponibles.</p>';
    }
    return `<div class="card fade-in" style="margin-top:2rem;"><div style="display:flex;justify-content:space-between;align-items:center;"><h2 class="neon-text">Tienda</h2><a href="#/cliente" class="btn-outline">Volver al Panel</a></div>
    <div style="display:flex;gap:2rem;flex-wrap:wrap;margin-top:2rem;">
        <div style="flex:2;min-width:300px;"><h3>Buscar Productos</h3>
            <form id="form-buscar" style="display:flex;gap:1rem;margin-bottom:1rem;"><input type="text" name="consulta" value="${esc(p.get('consulta') || '')}" class="form-control" placeholder="Buscar por nombre o categoría..."><button type="submit" class="btn-primary">Buscar</button></form>
            <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1rem;">${tarjetas}</div></div>
        <div style="flex:1;min-width:300px;background:rgba(31,40,51,.5);padding:1.5rem;border-radius:8px;"><h3 class="neon-text">Mi Lista Actual</h3>
            ${items.length ? `<ul style="list-style:none;margin-bottom:1.5rem;">${filas}</ul>${comparacion}<button id="confirmar-lista" class="btn-primary" style="width:100%;">Confirmar y Generar Código</button>` : '<p style="text-align:center;margin-top:2rem;">Tu lista está vacía.</p>'}
        </div></div></div>`;
};

vistas.pedidos = () => {
    if (!exigirRol('cliente')) return '';
    const codigos = bd.codigos_descuento.filter((c) => c.usuario_id === usuarioActual.id).sort((a, b) => b.id - a.id);
    const tarjetas = codigos.map((c) => `<div class="card" style="padding:1.5rem;background:rgba(31,40,51,.4);">
        <div style="display:flex;justify-content:space-between;margin-bottom:1rem;"><h3 class="neon-text" style="letter-spacing:1px;font-size:1.5rem;margin:0;">${esc(c.codigo)}</h3><span style="font-size:.8rem;color:#888;">${fecha(c.fecha_creacion)}</span></div>
        <p><strong>Descuento:</strong> ${c.porcentaje_descuento}% OFF</p><p style="color:#4CAF50;"><strong>Ahorro:</strong> ${dinero(c.monto_ahorro)}</p>
        ${c.monto_donacion > 0 ? `<p style="color:#ffeb3b;"><strong>Donado:</strong> ${dinero(c.monto_donacion)}</p>` : ''}
        <div style="text-align:center;border-top:1px solid rgba(102,252,241,.2);padding-top:1rem;margin-top:1rem;">${c.utilizado ? '<span style="color:#ff6b6b;">Código ya utilizado</span>' : `<span style="color:var(--azul-neon);">Código válido</span><div style="margin-top:.5rem;"><a href="#/codigo/${c.id}" class="btn-primary" style="font-size:.8rem;padding:.4rem 1rem;">Ver QR y Donar</a></div>`}</div></div>`).join('');
    return `<div class="card fade-in" style="margin-top:2rem;"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2rem;"><h2 class="neon-text">Pedidos Anteriores</h2><a href="#/cliente" class="btn-outline">Volver al Panel</a></div>
    ${codigos.length ? `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1.5rem;">${tarjetas}</div>` : '<div style="text-align:center;padding:3rem;"><p style="margin-bottom:1.5rem;">No tienes pedidos confirmados todavía.</p><a href="#/tienda" class="btn-primary">Comenzar a comprar</a></div>'}</div>`;
};

vistas.codigo = (p, id) => {
    if (!exigirRol('cliente')) return '';
    const c = bd.codigos_descuento.find((x) => x.id === parseInt(id, 10));
    if (!c || c.usuario_id !== usuarioActual.id) { ir('/cliente'); return ''; }
    let donacion = '';
    if (!c.utilizado && c.monto_donacion === 0) {
        donacion = `<div class="card" style="width:100%;max-width:400px;text-align:center;"><h4 class="neon-text">¿Quieres donar?</h4>
        <form id="form-donar" data-id="${c.id}" style="display:flex;flex-direction:column;gap:1rem;">
            <select name="tipo_donacion" id="tipo-donacion" class="form-control" required><option value="">Seleccione una opción...</option>
            ${c.monto_ahorro > 0 ? `<option value="ahorro">Donar ahorro de esta compra (${dinero(c.monto_ahorro)})</option>` : ''}<option value="personalizado">Donar monto específico</option></select>
            <input type="number" step="0.01" min="1" name="monto_personalizado" id="monto-personalizado" class="form-control" placeholder="Escribir monto a donar" style="display:none;">
            <button type="submit" class="btn-primary">Confirmar Donación</button></form></div>`;
    } else if (c.monto_donacion > 0) donacion = `<div class="card" style="width:100%;max-width:400px;text-align:center;border:1px solid var(--azul-neon);"><h4 class="neon-text-alt" style="margin:0 0 .4rem;">¡Has donado ${dinero(c.monto_donacion)}! Gracias.</h4><p style="margin:0;font-size:.9rem;color:#bbb;">Tu código QR se actualizó con la donación y sigue listo para presentar en caja.</p></div>`;
    const resumenDonacion = c.monto_donacion > 0 ? `<p style="font-size:1.15rem;margin:-1rem 0 1.5rem;color:#4CAF50;">❤️ Donación incluida: <strong>${dinero(c.monto_donacion)}</strong></p>` : '';
    const urlQr = `https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(c.codigo)}&t=${c.monto_donacion}`;
    return `<div class="fade-in" style="display:flex;flex-direction:column;align-items:center;text-align:center;padding:2rem;">
    <h1 class="neon-text" style="font-size:2.5rem;text-transform:uppercase;letter-spacing:2px;">Presenta este código en caja</h1>
    <h2 style="font-size:1.8rem;margin-bottom:2rem;">Tu compra es de <span class="neon-text-alt">${dinero(c.monto_total)}</span></h2>${resumenDonacion}
    <div style="background:#fff;padding:1.5rem;border-radius:12px;box-shadow:0 0 30px rgba(102,252,241,.3);margin-bottom:2rem;"><img src="${urlQr}" alt="Código QR" style="display:block;"></div>
    <h3 style="letter-spacing:3px;font-size:1.5rem;margin-bottom:2rem;color:var(--azul-neon);">${esc(c.codigo)}</h3>${donacion}
    <div style="margin-top:3rem;"><a href="#/cliente" class="btn-outline">Volver a Mi Panel</a></div></div>`;
};

vistas.mercado = () => {
    if (!exigirRol('mercado')) return '';
    const mercado = miMercado();
    const codigos = bd.codigos_descuento.filter((c) => c.mercado_id === mercado.id);
    const mes = new Date().getMonth();
    const delMes = codigos.filter((c) => new Date(c.fecha_creacion).getMonth() === mes);
    const unicos = (a) => new Set(a.map((c) => c.usuario_id)).size;
    const suma = (a) => a.reduce((s, c) => s + c.monto_total, 0);
    const totalRecaudado = Math.round(codigos.filter((c) => c.utilizado && (c.monto_donacion || 0) > 0).reduce((s, c) => s + Number(c.monto_donacion || 0), 0) * 100) / 100;
    const rendiciones = (bd.rendiciones_donacion || []).filter((r) => r.mercado_id === mercado.id).sort((a, b) => new Date(b.fecha_rendicion) - new Date(a.fecha_rendicion));
    const totalRendido = Math.round(rendiciones.reduce((s, r) => s + Number(r.monto || 0), 0) * 100) / 100;
    const saldoCaja = Math.max(0, Math.round((totalRecaudado - totalRendido) * 100) / 100);
    const filasRendiciones = rendiciones.map((r) => `<tr style="border-bottom:1px solid rgba(255,255,255,.08);"><td style="padding:.65rem;color:#aaa;">${fecha(r.fecha_rendicion)}</td><td style="padding:.65rem;font-weight:500;">${esc(r.entidad_destino)}</td><td style="padding:.65rem;color:#bbb;">${esc(r.comprobante || '—')}</td><td style="padding:.65rem;text-align:right;color:#4CAF50;font-weight:bold;">${dinero(r.monto)}</td></tr>`).join('');
    const cajaDonacionesHtml = `<div class="card" style="margin-bottom:2.5rem;border:1px solid var(--rosa-neon);background:rgba(31,40,51,.55);">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem;margin-bottom:1.2rem;">
            <div><h3 class="neon-text-alt" style="margin:0;">❤️ Caja de Donaciones</h3><p style="margin:.25rem 0 0;font-size:.9rem;color:#bbb;">Fondos recaudados en caja por donaciones de pedidos canjeados para rendir a entidades beneficiarias.</p></div>
            ${saldoCaja > 0 ? '<button type="button" id="alternar-rendicion" class="btn-primary" style="padding:.65rem 1.3rem;">Registrar Entrega / Rendición</button>' : '<span style="font-size:.9rem;color:#888;border:1px solid rgba(255,255,255,.15);padding:.45rem .9rem;border-radius:20px;">Sin saldo pendiente</span>'}</div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem;margin-bottom:1.2rem;">
            <div style="background:rgba(11,12,16,.55);border:1px solid rgba(255,42,75,.35);border-radius:8px;padding:1rem;text-align:center;"><div style="font-size:.85rem;color:#bbb;margin-bottom:.3rem;">Saldo Pendiente en Caja</div><div class="neon-text-alt" style="font-size:1.8rem;font-weight:bold;">${dinero(saldoCaja)}</div></div>
            <div style="background:rgba(11,12,16,.55);border:1px solid rgba(76,175,80,.35);border-radius:8px;padding:1rem;text-align:center;"><div style="font-size:.85rem;color:#bbb;margin-bottom:.3rem;">Total Rendido / Entregado</div><div style="font-size:1.8rem;font-weight:bold;color:#4CAF50;">${dinero(totalRendido)}</div></div>
            <div style="background:rgba(11,12,16,.55);border:1px solid rgba(102,252,241,.25);border-radius:8px;padding:1rem;text-align:center;"><div style="font-size:.85rem;color:#bbb;margin-bottom:.3rem;">Recaudado Histórico</div><div class="neon-text" style="font-size:1.8rem;font-weight:bold;">${dinero(totalRecaudado)}</div></div></div>
        ${saldoCaja > 0 ? `<div id="caja-rendicion" style="display:none;background:rgba(11,12,16,.7);border:1px solid var(--azul-neon);border-radius:8px;padding:1.25rem;margin-bottom:1.2rem;"><h4 class="neon-text" style="margin-top:0;">Registrar Rendición de Donación</h4>
            <form id="form-rendicion"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin-bottom:1rem;">
                <div><label>Entidad Beneficiaria</label><input type="text" name="entidad_destino" list="entidades-sugeridas" class="form-control" placeholder="Ej: Banco de Alimentos Mendoza" required><datalist id="entidades-sugeridas"><option value="Banco de Alimentos Mendoza"><option value="Comedor Comunitario Maipú"><option value="Cruz Roja Filial Mendoza"><option value="Cáritas Parroquial Maipú"></datalist></div>
                <div><label>Monto a Rendir ($)</label><input type="number" step="0.01" min="0.01" max="${saldoCaja.toFixed(2)}" name="monto" value="${saldoCaja.toFixed(2)}" class="form-control" required></div>
                <div><label>N° Comprobante / Referencia (opcional)</label><input type="text" name="comprobante" class="form-control" placeholder="Ej: TRANSF-001234"></div></div>
            <div style="display:flex;gap:.75rem;"><button type="submit" class="btn-primary">Confirmar Rendición</button><button type="button" id="cancelar-rendicion" class="btn-outline">Cancelar</button></div></form></div>` : ''}
        ${rendiciones.length ? `<details style="margin-top:.5rem;"><summary style="cursor:pointer;color:var(--azul-neon);font-weight:600;">Ver Historial de Rendiciones (${rendiciones.length})</summary><div style="overflow-x:auto;margin-top:.8rem;"><table style="width:100%;border-collapse:collapse;text-align:left;font-size:.92rem;"><thead><tr style="border-bottom:1px solid var(--azul-neon-oscuro);color:var(--azul-neon);"><th style="padding:.65rem;">Fecha</th><th style="padding:.65rem;">Entidad Beneficiaria</th><th style="padding:.65rem;">Comprobante</th><th style="padding:.65rem;text-align:right;">Monto</th></tr></thead><tbody>${filasRendiciones}</tbody></table></div></details>` : ''}</div>`;
    const precios = bd.precios_mercado.filter((pm) => pm.mercado_id === mercado.id);
    const opciones = bd.productos.map((x) => `<option value="${x.id}">${esc(x.nombre)} (${esc(x.categoria)})</option>`).join('');
    const filas = precios.map((pm) => { const x = producto(pm.producto_id); return `<tr style="border-bottom:1px solid rgba(102,252,241,.2);">
        <td style="padding:1rem;color:#aaa;">#${x.id}</td><td style="padding:1rem;font-weight:500;">${esc(x.nombre)}</td><td style="padding:1rem;">${esc(x.categoria)}</td>
        <td style="padding:1rem;" class="neon-text">${dinero(pm.precio)}</td><td style="padding:1rem;"><span style="padding:.2rem .6rem;border-radius:4px;background:${pm.stock > 0 ? 'rgba(0,243,255,.12)' : 'rgba(255,42,75,.2)'};color:${pm.stock > 0 ? 'var(--azul-neon)' : 'var(--rosa-neon)'};font-weight:bold;">${pm.stock} u.</span></td>
        <td style="padding:1rem;">${fecha(pm.ultima_actualizacion)}</td><td style="padding:1rem;"><button class="btn-outline editar" data-id="${pm.id}" style="padding:.3rem .8rem;font-size:.8rem;">Editar</button></td></tr>`; }).join('');
    return `<div class="card fade-in" style="margin-top:2rem;">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--azul-neon-oscuro);padding-bottom:1rem;margin-bottom:2rem;flex-wrap:wrap;gap:1rem;"><h2 class="neon-text" style="margin:0;">Panel del Mercado: ${esc(mercado.nombre)}</h2><a href="#/escanear" class="btn-primary">📷 Escanear Código de Comprador</a></div>
    <h3 class="neon-text">Estadísticas</h3>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1.5rem;margin-bottom:2rem;">
        <div class="card" style="text-align:center;border:1px solid var(--azul-neon);"><h4>Listas de Compras (Mes)</h4><div class="neon-text" style="font-size:2.5rem;font-weight:bold;">${delMes.length}</div><p style="font-size:.8rem;color:#888;">Histórico global: ${codigos.length}</p></div>
        <div class="card" style="text-align:center;border:1px solid var(--rosa-neon);"><h4>Clientes Nuevos (Mes)</h4><div class="neon-text-alt" style="font-size:2.5rem;font-weight:bold;">${unicos(delMes)}</div><p style="font-size:.8rem;color:#888;">Histórico global: ${unicos(codigos)}</p></div>
        <div class="card" style="text-align:center;border:1px solid var(--azul-neon-oscuro);"><h4>Ingresos Potenciales (Mes)</h4><div style="font-size:2.5rem;font-weight:bold;color:#4CAF50;">${dinero(suma(delMes))}</div><p style="font-size:.8rem;color:#888;">Histórico global: ${dinero(suma(codigos))}</p></div></div>
    ${cajaDonacionesHtml}
    <div style="margin-bottom:3rem;display:flex;justify-content:center;gap:1rem;flex-wrap:wrap;">
        <button type="button" id="alternar-buscar" class="btn-primary" style="font-size:1.1rem;padding:.8rem 2rem;">🔍 Buscar Producto</button>
        <button type="button" id="alternar-nuevo" class="btn-primary" style="font-size:1.1rem;padding:.8rem 2rem;">+ Nuevo Producto</button>
    </div>
    <div id="caja-buscar" class="card" style="display:none;margin-bottom:2rem;border-color:var(--azul-neon);"><h3 class="neon-text" style="margin-top:0;">Buscar Producto en Mis Precios</h3>
        <div style="display:flex;gap:1rem;flex-wrap:wrap;align-items:center;"><input type="text" id="entrada-buscar-producto" class="form-control" placeholder="Buscar por nombre, categoría o ID (ej: Leche, Lácteos, #1)..." style="flex:1;min-width:240px;"><button type="button" id="limpiar-buscar-producto" class="btn-outline">Limpiar</button></div>
        <p id="sin-resultados-busqueda" style="display:none;color:var(--rosa-neon);margin:.8rem 0 0;font-size:.9rem;">No se encontraron productos que coincidan con la búsqueda.</p></div>
    <div id="caja-nuevo" class="card" style="display:none;margin-bottom:2rem;border-color:var(--azul-neon);"><h3 class="neon-text">Actualizar Precio de Producto</h3>
    <form id="form-precio"><div style="margin-bottom:1.5rem;"><label style="margin-right:1rem;cursor:pointer;"><input type="radio" name="modo" value="existente" checked> Seleccionar Existente</label><label style="cursor:pointer;"><input type="radio" name="modo" value="nuevo"> Crear Nuevo Producto</label></div>
    <div style="display:flex;gap:1rem;flex-wrap:wrap;">
        <div class="form-group" id="div-existente" style="flex:1;min-width:200px;"><label>Producto Existente (Catálogo):</label><select name="producto_id" class="form-control"><option value="">-- Seleccionar --</option>${opciones}</select></div>
        <div class="form-group" id="div-nuevo" style="display:none;flex:2;min-width:300px;border-left:2px solid var(--azul-neon);padding-left:1rem;"><label>Nombre del Producto:</label><input type="text" name="nombre" class="form-control" style="margin-bottom:1rem;" placeholder="Ej: Galletas dulces"><label>Categoría:</label><input type="text" name="categoria" class="form-control" style="margin-bottom:1rem;" placeholder="Ej: Despensa"><label>Imagen del Producto:</label><input type="file" name="imagen" class="form-control" accept="image/*"></div>
        <div class="form-group" style="flex:1;min-width:150px;"><label>Precio ($):</label><input type="number" step="0.01" name="precio" class="form-control" required placeholder="Ej: 150.50"></div>
        <div class="form-group" style="flex:1;min-width:120px;"><label>Stock:</label><input type="number" step="1" min="0" name="stock" class="form-control" value="100" required></div>
        <div class="form-group" style="width:100%;"><button type="submit" class="btn-primary" style="height:45px;width:100%;">Guardar Precio y/o Producto</button></div></div></form></div>
    <div id="modal-editar" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.75);z-index:1000;align-items:center;justify-content:center;padding:1rem;"><div class="card" style="width:100%;max-width:500px;border:2px solid var(--azul-neon);background:#12171f;">
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid var(--azul-neon-oscuro);padding-bottom:.8rem;margin-bottom:1.2rem;"><h3 class="neon-text" style="margin:0;">Editar Producto</h3><button id="cerrar-modal" style="background:none;border:none;color:#aaa;font-size:1.5rem;cursor:pointer;">&times;</button></div>
        <form id="form-editar"><input type="hidden" name="pm_id">
        <div class="form-group"><label>ID del Producto:</label><input type="number" name="producto_id" class="form-control" min="1" required></div>
        <div class="form-group"><label>Nombre del Producto:</label><input type="text" name="nombre" class="form-control" required></div>
        <div style="display:flex;gap:1rem;margin-bottom:1.5rem;"><div class="form-group" style="flex:1;"><label>Precio ($):</label><input type="number" step="0.01" min="0" name="precio" class="form-control" required></div><div class="form-group" style="flex:1;"><label>Stock (Unidades):</label><input type="number" step="1" min="0" name="stock" class="form-control" required></div></div>
        <div style="display:flex;gap:1rem;justify-content:flex-end;"><button type="button" id="cancelar-modal" class="btn-outline">Cancelar</button><button type="submit" class="btn-primary">Guardar Cambios</button></div></form></div></div>
    <h3 style="margin-bottom:1rem;">Mis Precios Publicados</h3>
    ${precios.length ? `<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;text-align:left;"><thead><tr style="border-bottom:1px solid var(--azul-neon-oscuro);color:var(--azul-neon);"><th style="padding:1rem;">ID</th><th style="padding:1rem;">Producto</th><th style="padding:1rem;">Categoría</th><th style="padding:1rem;">Precio</th><th style="padding:1rem;">Stock</th><th style="padding:1rem;">Última Actualización</th><th style="padding:1rem;">Acciones</th></tr></thead><tbody id="cuerpo-tabla-precios">${filas}</tbody></table></div>` : '<p style="text-align:center;margin:2rem 0;">No tienes precios actualizados. ¡Agrega uno para empezar!</p>'}</div>`;
};

vistas.escanear = (p) => {
    if (!exigirRol('mercado')) return '';
    const mercado = miMercado();
    const texto = (p.get('codigo') || '').trim();
    const codigo = texto ? bd.codigos_descuento.find((c) => c.codigo.toUpperCase() === texto.toUpperCase()) : null;
    const cabecera = `<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--azul-neon-oscuro);padding-bottom:1rem;margin-bottom:2rem;flex-wrap:wrap;gap:1rem;"><div><h2 class="neon-text" style="margin:0;">Escanear Código de Comprador</h2><p style="color:#aaa;margin:.3rem 0 0;">Comercio: <strong>${esc(mercado.nombre)}</strong></p></div><div style="display:flex;gap:.75rem;"><a href="#/mercado" class="btn-outline" style="padding:.5rem 1rem;font-size:.9rem;">Ir a Mi Panel</a><a href="#/" class="btn-outline" style="padding:.5rem 1rem;font-size:.9rem;">Inicio</a></div></div>`;
    if (!codigo) {
        return `<div class="fade-in" style="max-width:850px;margin:2rem auto;">${cabecera}
        ${texto ? `<div class="alert alert-error">No se encontró ningún pedido con el código "${esc(texto)}".</div>` : ''}
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1.5rem;">
        <div class="card" style="text-align:center;border:1px solid var(--azul-neon);"><h3 class="neon-text">Lector QR con Cámara</h3><p style="font-size:.9rem;color:#bbb;">Apuntá la cámara al código QR del comprador o subí una captura.</p>
            <div id="lector-qr" style="width:100%;border-radius:8px;overflow:hidden;margin-bottom:1rem;"></div>
            <div style="display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap;"><button id="iniciar-camara" class="btn-primary">Activar Cámara</button><button id="detener-camara" class="btn-outline" style="display:none;">Detener Cámara</button>
            <label class="btn-outline" style="cursor:pointer;">Escanear desde Imagen<input type="file" id="archivo-qr" accept="image/*" style="display:none;"></label></div><p id="estado-camara" style="font-size:.85rem;color:var(--azul-neon);margin-top:.8rem;"></p></div>
        <div class="card" style="display:flex;flex-direction:column;justify-content:center;"><h3 class="neon-text">Ingreso Manual</h3><p style="font-size:.9rem;color:#bbb;margin-bottom:1.5rem;">Escribí el código alfanumérico (ej. <code>MaipuAhorra-XXXXXX</code>):</p>
            <form id="form-codigo" style="display:flex;flex-direction:column;gap:1rem;"><input type="text" name="codigo" class="form-control" placeholder="Ej: MaipuAhorra-A1B2C3" style="font-size:1.2rem;letter-spacing:2px;text-align:center;" required><button type="submit" class="btn-primary" style="padding:.9rem;">Buscar Pedido</button></form></div></div></div>`;
    }
    const comprador = bd.usuarios.find((u) => u.id === codigo.usuario_id);
    const objetivo = codigo.mercado_id || mercado.id;
    let subtotal = 0;
    const lineas = bd.items_lista_compras.filter((i) => i.lista_id === codigo.lista_id).map((i) => {
        const pm = bd.precios_mercado.find((x) => x.mercado_id === objetivo && x.producto_id === i.producto_id);
        const unit = pm ? pm.precio : 0; subtotal += unit * i.cantidad;
        const pr = producto(i.producto_id);
        return `<tr style="border-bottom:1px solid rgba(255,255,255,.06);"><td style="padding:.75rem;font-weight:500;">${esc(pr?.nombre)}</td><td style="padding:.75rem;color:#aaa;">${esc(pr?.categoria)}</td><td style="padding:.75rem;text-align:center;font-weight:bold;">${i.cantidad}</td><td style="padding:.75rem;text-align:right;">${dinero(unit)}</td><td style="padding:.75rem;text-align:right;font-weight:bold;">${dinero(unit * i.cantidad)}</td></tr>`;
    }).join('');
    if (subtotal === 0 && codigo.monto_total > 0) subtotal = codigo.monto_total;
    const descuento = subtotal * (codigo.porcentaje_descuento / 100);
    const otro = codigo.mercado_id && codigo.mercado_id !== mercado.id;
    return `<div class="fade-in" style="max-width:850px;margin:2rem auto;">${cabecera}
    <div class="card" style="border:2px solid ${codigo.utilizado ? 'var(--rosa-neon)' : 'var(--azul-neon)'};">
    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:1rem;border-bottom:1px solid rgba(255,255,255,.1);padding-bottom:1rem;margin-bottom:1.5rem;"><div>
        <span style="font-size:.85rem;color:#aaa;text-transform:uppercase;">Código de Descuento</span><h2 class="neon-text" style="margin:.2rem 0;letter-spacing:2px;">${esc(codigo.codigo)}</h2>
        <p style="color:#ccc;"><strong>Cliente:</strong> ${esc(comprador?.nombre_usuario)} (${esc(comprador?.correo)})</p><p style="color:#999;font-size:.85rem;"><strong>Fecha de emisión:</strong> ${fecha(codigo.fecha_creacion)}</p>
        ${otro ? `<p style="color:#ffb74d;">⚠️ Este código fue cotizado originalmente para otro comercio (${esc(bd.mercados.find((m) => m.id === codigo.mercado_id)?.nombre)}).</p>` : ''}</div>
        <div>${codigo.utilizado ? '<span style="background:rgba(255,42,75,.2);border:1px solid var(--rosa-neon);color:var(--rosa-neon);padding:.5rem 1rem;border-radius:6px;font-weight:bold;">❌ CÓDIGO YA UTILIZADO</span>' : '<span style="background:rgba(0,243,255,.15);border:1px solid var(--azul-neon);color:var(--azul-neon);padding:.5rem 1rem;border-radius:6px;font-weight:bold;">✅ CÓDIGO VÁLIDO DISPONIBLE</span>'}</div></div>
    <h3>Detalle del Pedido</h3><div style="overflow-x:auto;margin-bottom:1.5rem;"><table style="width:100%;border-collapse:collapse;text-align:left;"><thead><tr style="border-bottom:1px solid var(--azul-neon-oscuro);color:var(--azul-neon);"><th style="padding:.75rem;">Producto</th><th style="padding:.75rem;">Categoría</th><th style="padding:.75rem;text-align:center;">Cantidad</th><th style="padding:.75rem;text-align:right;">Precio Unit.</th><th style="padding:.75rem;text-align:right;">Subtotal</th></tr></thead><tbody>${lineas}</tbody></table></div>
    <div style="background:rgba(11,12,16,.6);border:1px solid rgba(102,252,241,.25);border-radius:8px;padding:1.25rem;margin-bottom:1.5rem;">
        <div style="display:flex;justify-content:space-between;margin-bottom:.6rem;"><span>Valor Subtotal del Pedido:</span><span>${dinero(subtotal)}</span></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:.6rem;color:var(--azul-neon);"><span>Descuento por usar la App (${codigo.porcentaje_descuento.toFixed(0)}%):</span><span>- ${dinero(descuento)}</span></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:.6rem;"><span>Importe de la Compra (Ingreso Comercio):</span><span style="font-weight:600;">${dinero(subtotal - descuento)}</span></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:.8rem;"><span>Donación del Comprador <small style="color:#999;">(→ Caja de Donaciones)</small>:</span>${codigo.monto_donacion > 0 ? `<span class="neon-text-alt" style="font-weight:bold;">+ ❤️ ${dinero(codigo.monto_donacion)}</span>` : '<span style="color:#888;">$0.00 (Sin donación)</span>'}</div>
        <div style="display:flex;justify-content:space-between;padding-top:.8rem;border-top:1px solid rgba(255,255,255,.15);font-size:1.4rem;font-weight:bold;"><span class="neon-text">TOTAL A COBRAR EN CAJA:</span><span style="color:#4CAF50;">${dinero((subtotal - descuento) + Number(codigo.monto_donacion || 0))}</span></div>
        ${codigo.monto_donacion > 0 ? `<p style="margin:.7rem 0 0;font-size:.85rem;color:#bbb;text-align:right;">Al canjear este pedido, <strong>${dinero(codigo.monto_donacion)}</strong> se acreditarán automáticamente en tu <strong>Caja de Donaciones</strong>.</p>` : ''}</div>
    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:1rem;"><div style="display:flex;gap:.75rem;flex-wrap:wrap;">
        ${codigo.utilizado ? '' : `<button id="canjear" data-id="${codigo.id}" class="btn-primary" style="padding:.85rem 1.8rem;font-weight:bold;">✓ Aceptar y Canjear Pedido</button>`}
        <a href="#/escanear" class="btn-outline" style="padding:.85rem 1.5rem;border-color:var(--rosa-neon);color:var(--rosa-neon);">✕ Cancelar / Escanear Otro</a></div>
        <button onclick="window.print()" class="btn-outline" style="padding:.75rem 1.2rem;font-size:.9rem;">🖨️ Imprimir Comprobante</button></div></div></div>`;
};

// ---------- Eventos por vista ----------
const eventos = {};

eventos.login = () => {
    document.getElementById('form-login').onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(e.target);
        const u = bd.usuarios.find((x) => x.correo === f.get('correo'));
        if (!u || !(await verificarContrasena(u.contrasena, f.get('contrasena')))) return aviso('Correo electrónico o contraseña incorrectos', 'error');
        if (!u.esta_verificado) return aviso('Tu cuenta aún no fue verificada.', 'error');
        (f.get('recordar') ? localStorage : sessionStorage).setItem('sesion_id', u.id);
        usuarioActual = u; aviso('Sesión iniciada correctamente'); ir(u.rol === 'mercado' ? '/mercado' : '/cliente');
    };
};

eventos.registro = () => {
    document.getElementById('form-registro').onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(e.target); const rol = e.target.dataset.rol;
        await cargarBd();
        if (bd.usuarios.some((u) => u.correo === f.get('correo') || u.nombre_usuario === f.get('nombre_usuario'))) return aviso('El correo electrónico o nombre de usuario ya está registrado.', 'error');
        const usuario = { id: nuevoId('usuarios'), nombre_usuario: f.get('nombre_usuario').trim(), correo: f.get('correo').trim(), contrasena: await hashearContrasena(f.get('contrasena')), rol, esta_verificado: true };
        bd.usuarios.push(usuario);
        if (rol === 'mercado') bd.mercados.push({ id: nuevoId('mercados'), nombre: f.get('nombre_mercado').trim(), direccion: f.get('direccion').trim(), usuario_id: usuario.id });
        await guardarBd();
        aviso('¡Registro exitoso! Ya puedes iniciar sesión.'); ir('/login');
    };
};

eventos.perfil = () => {
    document.getElementById('form-perfil').onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(e.target);
        await cargarBd(); cargarSesion();
        if (bd.usuarios.some((u) => u.id !== usuarioActual.id && (u.correo === f.get('correo') || u.nombre_usuario === f.get('nombre_usuario')))) return aviso('Ese correo o nombre de usuario ya está en uso por otra cuenta.', 'error');
        const u = bd.usuarios.find((x) => x.id === usuarioActual.id);
        u.nombre_usuario = f.get('nombre_usuario').trim(); u.correo = f.get('correo').trim();
        if (f.get('contrasena').trim()) u.contrasena = await hashearContrasena(f.get('contrasena'));
        await guardarBd(); usuarioActual = u; aviso('Perfil actualizado con éxito.'); ir(u.rol === 'mercado' ? '/mercado' : '/cliente');
    };
};

eventos.tienda = () => {
    document.getElementById('form-buscar').onsubmit = (e) => { e.preventDefault(); ir('/tienda?consulta=' + encodeURIComponent(new FormData(e.target).get('consulta'))); };
    document.querySelectorAll('.form-agregar').forEach((form) => {
        const entrada = form.querySelector('input[name=cantidad]');
        form.querySelector('.menos').onclick = () => { if (entrada.value > 1) entrada.value--; };
        form.querySelector('.mas').onclick = () => { entrada.value = parseInt(entrada.value, 10) + 1; };
        form.onsubmit = async (e) => {
            e.preventDefault();
            await cargarBd();
            let lista = listaActiva();
            if (!lista || listaTieneCodigo(lista)) { lista = { id: nuevoId('listas_compras'), usuario_id: usuarioActual.id, nombre: 'Mi Lista', fecha_creacion: ahora() }; bd.listas_compras.push(lista); }
            const pid = parseInt(form.dataset.id, 10); const cant = parseInt(entrada.value, 10);
            const existente = bd.items_lista_compras.find((i) => i.lista_id === lista.id && i.producto_id === pid);
            if (existente) existente.cantidad += cant; else bd.items_lista_compras.push({ id: nuevoId('items_lista_compras'), lista_id: lista.id, producto_id: pid, cantidad: cant });
            await guardarBd(); aviso('Producto agregado a la lista!'); render();
        };
    });
    document.querySelectorAll('.quitar').forEach((b) => b.onclick = async () => {
        await cargarBd();
        const item = bd.items_lista_compras.find((i) => i.id === parseInt(b.dataset.id, 10));
        const lista = item && bd.listas_compras.find((l) => l.id === item.lista_id);
        if (lista && lista.usuario_id === usuarioActual.id) { bd.items_lista_compras = bd.items_lista_compras.filter((i) => i.id !== item.id); await guardarBd(); }
        render();
    });
    const confirmar = document.getElementById('confirmar-lista');
    if (confirmar) confirmar.onclick = async () => {
        await cargarBd();
        const lista = listaActiva();
        const totales = totalesPorMercado(lista);
        const masBarato = totales.length ? totales[0].total : 0;
        const ahorro = totales.length >= 2 ? totales[totales.length - 1].total - totales[0].total : 0;
        const letras = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
        const azar = crypto.getRandomValues(new Uint8Array(6));
        const codigo = { id: nuevoId('codigos_descuento'), codigo: 'MaipuAhorra-' + [...azar].map((b) => letras[b % letras.length]).join(''), usuario_id: usuarioActual.id, lista_id: lista.id, mercado_id: totales.length ? totales[0].mercado_id : null, porcentaje_descuento: 10, fecha_creacion: ahora(), utilizado: false, monto_ahorro: ahorro, monto_donacion: 0, monto_total: masBarato };
        bd.codigos_descuento.push(codigo); await guardarBd();
        aviso('¡Lista confirmada! Tu código es ' + codigo.codigo); ir('/codigo/' + codigo.id);
    };
};

eventos.codigo = () => {
    const form = document.getElementById('form-donar');
    if (!form) return;
    const tipo = document.getElementById('tipo-donacion'); const monto = document.getElementById('monto-personalizado');
    tipo.onchange = () => { monto.style.display = tipo.value === 'personalizado' ? 'block' : 'none'; monto.required = tipo.value === 'personalizado'; };
    form.onsubmit = async (e) => {
        e.preventDefault();
        const boton = form.querySelector('button[type="submit"]');
        if (boton) { boton.disabled = true; boton.textContent = 'Actualizando QR...'; }
        await cargarBd();
        const c = bd.codigos_descuento.find((x) => x.id === parseInt(form.dataset.id, 10));
        if (!c || c.usuario_id !== usuarioActual.id) return;
        c.monto_donacion = tipo.value === 'ahorro' ? c.monto_ahorro : parseFloat(monto.value || 0);
        await guardarBd();
        aviso(`¡Gracias por tu donación de ${dinero(c.monto_donacion)}! Tu código QR se actualizó.`);
        await render();
    };
};

function redimensionarImagen(archivo) {
    return new Promise((resolve) => {
        const lector = new FileReader();
        lector.onload = () => {
            const img = new Image();
            img.onload = () => {
                const escala = Math.min(1, 300 / Math.max(img.width, img.height));
                const lienzo = document.createElement('canvas');
                lienzo.width = img.width * escala; lienzo.height = img.height * escala;
                lienzo.getContext('2d').drawImage(img, 0, 0, lienzo.width, lienzo.height);
                resolve(lienzo.toDataURL('image/jpeg', 0.7));
            };
            img.src = lector.result;
        };
        lector.readAsDataURL(archivo);
    });
}

eventos.mercado = () => {
    const cerrar = () => { document.getElementById('modal-editar').style.display = 'none'; };
    const btnRendicion = document.getElementById('alternar-rendicion');
    const cajaRendicion = document.getElementById('caja-rendicion');
    if (btnRendicion && cajaRendicion) btnRendicion.onclick = () => { cajaRendicion.style.display = cajaRendicion.style.display === 'none' ? 'block' : 'none'; };
    const btnCancelarRendicion = document.getElementById('cancelar-rendicion');
    if (btnCancelarRendicion && cajaRendicion) btnCancelarRendicion.onclick = () => { cajaRendicion.style.display = 'none'; };
    const formRendicion = document.getElementById('form-rendicion');
    if (formRendicion) formRendicion.onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(formRendicion);
        const entidad = (f.get('entidad_destino') || '').trim();
        const monto = parseFloat(f.get('monto') || 0);
        const comprobante = (f.get('comprobante') || '').trim() || null;
        if (!entidad) return aviso('Indicá la entidad beneficiaria de la donación.', 'error');
        await cargarBd();
        const mercado = miMercado();
        const recaudado = Math.round(bd.codigos_descuento.filter((c) => c.mercado_id === mercado.id && c.utilizado && (c.monto_donacion || 0) > 0).reduce((s, c) => s + Number(c.monto_donacion || 0), 0) * 100) / 100;
        const rendido = Math.round(bd.rendiciones_donacion.filter((r) => r.mercado_id === mercado.id).reduce((s, r) => s + Number(r.monto || 0), 0) * 100) / 100;
        const saldo = Math.max(0, Math.round((recaudado - rendido) * 100) / 100);
        if (!monto || monto <= 0) return aviso('El monto a rendir debe ser mayor a $0.', 'error');
        if (monto > saldo + 0.001) return aviso(`No podés rendir más que el saldo disponible en caja (${dinero(saldo)}).`, 'error');
        bd.rendiciones_donacion.push({ id: nuevoId('rendiciones_donacion'), mercado_id: mercado.id, entidad_destino: entidad, monto: Math.round(monto * 100) / 100, comprobante, fecha_rendicion: ahora() });
        await guardarBd();
        aviso(`¡Rendición registrada! Se destinaron ${dinero(monto)} a "${entidad}".`);
        render();
    };
    const cajaBuscar = document.getElementById('caja-buscar');
    const entradaBuscar = document.getElementById('entrada-buscar-producto');
    const normalizar = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    const filtrarPrecios = () => {
        const q = normalizar((entradaBuscar?.value || '').trim());
        const filas = document.querySelectorAll('#cuerpo-tabla-precios tr');
        let visibles = 0;
        filas.forEach((f) => {
            const texto = normalizar((f.cells[0]?.textContent || '') + ' ' + (f.cells[1]?.textContent || '') + ' ' + (f.cells[2]?.textContent || ''));
            const ok = !q || texto.includes(q);
            f.style.display = ok ? '' : 'none';
            if (ok) visibles++;
        });
        const sinRes = document.getElementById('sin-resultados-busqueda');
        if (sinRes) sinRes.style.display = (q && visibles === 0) ? 'block' : 'none';
    };
    document.getElementById('alternar-buscar').onclick = () => {
        cajaBuscar.style.display = cajaBuscar.style.display === 'none' ? 'block' : 'none';
        if (cajaBuscar.style.display === 'block') entradaBuscar.focus();
    };
    if (entradaBuscar) entradaBuscar.oninput = filtrarPrecios;
    const btnLimpiarBuscar = document.getElementById('limpiar-buscar-producto');
    if (btnLimpiarBuscar) btnLimpiarBuscar.onclick = () => { entradaBuscar.value = ''; filtrarPrecios(); entradaBuscar.focus(); };
    document.getElementById('alternar-nuevo').onclick = () => { const c = document.getElementById('caja-nuevo'); c.style.display = c.style.display === 'none' ? 'block' : 'none'; };
    document.querySelectorAll('input[name=modo]').forEach((r) => r.onchange = () => {
        const nuevo = document.querySelector('input[name=modo]:checked').value === 'nuevo';
        document.getElementById('div-existente').style.display = nuevo ? 'none' : 'block';
        document.getElementById('div-nuevo').style.display = nuevo ? 'block' : 'none';
    });
    document.getElementById('form-precio').onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(e.target);
        await cargarBd();
        const mercado = miMercado();
        let pid;
        if (f.get('modo') === 'existente') {
            pid = parseInt(f.get('producto_id'), 10);
            if (!pid) return aviso('Debe seleccionar un producto.', 'error');
        } else {
            if (!f.get('nombre').trim() || !f.get('categoria').trim()) return aviso('Nombre y categoría son requeridos para un nuevo producto.', 'error');
            const archivo = f.get('imagen');
            const imagen = archivo && archivo.size ? await redimensionarImagen(archivo) : null;
            pid = nuevoId('productos');
            bd.productos.push({ id: pid, nombre: f.get('nombre').trim(), categoria: f.get('categoria').trim(), url_imagen: imagen });
        }
        const precio = parseFloat(f.get('precio')); const stock = parseInt(f.get('stock'), 10);
        const pm = bd.precios_mercado.find((x) => x.mercado_id === mercado.id && x.producto_id === pid);
        if (pm) { pm.precio = precio; pm.stock = stock; pm.ultima_actualizacion = ahora(); }
        else bd.precios_mercado.push({ id: nuevoId('precios_mercado'), mercado_id: mercado.id, producto_id: pid, precio, stock, ultima_actualizacion: ahora() });
        await guardarBd(); aviso('Precio y producto actualizados correctamente'); render();
    };
    document.querySelectorAll('.editar').forEach((b) => b.onclick = () => {
        const pm = bd.precios_mercado.find((x) => x.id === parseInt(b.dataset.id, 10)); const pr = producto(pm.producto_id);
        const f = document.getElementById('form-editar');
        f.pm_id.value = pm.id; f.producto_id.value = pr.id; f.nombre.value = pr.nombre; f.precio.value = pm.precio.toFixed(2); f.stock.value = pm.stock;
        document.getElementById('modal-editar').style.display = 'flex';
    });
    document.getElementById('cerrar-modal').onclick = cerrar; document.getElementById('cancelar-modal').onclick = cerrar;
    document.getElementById('form-editar').onsubmit = async (e) => {
        e.preventDefault();
        const f = new FormData(e.target);
        await cargarBd();
        const mercado = miMercado();
        const pm = bd.precios_mercado.find((x) => x.id === parseInt(f.get('pm_id'), 10));
        if (!pm || pm.mercado_id !== mercado.id) return aviso('No tienes permiso para editar este registro.', 'error');
        const nuevoPid = parseInt(f.get('producto_id'), 10); const pr = producto(pm.producto_id);
        if (nuevoPid !== pr.id) {
            if (producto(nuevoPid)) return aviso(`El ID de producto ${nuevoPid} ya está en uso por "${producto(nuevoPid).nombre}".`, 'error');
            bd.precios_mercado.forEach((x) => { if (x.producto_id === pr.id) x.producto_id = nuevoPid; });
            bd.items_lista_compras.forEach((x) => { if (x.producto_id === pr.id) x.producto_id = nuevoPid; });
            pr.id = nuevoPid;
        }
        pr.nombre = f.get('nombre').trim(); pm.precio = parseFloat(f.get('precio')); pm.stock = parseInt(f.get('stock'), 10); pm.ultima_actualizacion = ahora();
        await guardarBd(); aviso('Producto actualizado correctamente (ID, nombre, precio y stock).'); render();
    };
};

async function detenerCamara() { if (lectorQr && lectorQr.isScanning) { try { await lectorQr.stop(); } catch (e) { /* ya detenida */ } } }

eventos.escanear = () => {
    const canjear = document.getElementById('canjear');
    if (canjear) canjear.onclick = async () => {
        await cargarBd();
        const c = bd.codigos_descuento.find((x) => x.id === parseInt(canjear.dataset.id, 10));
        if (c.utilizado) aviso(`El código ${c.codigo} ya había sido utilizado anteriormente.`, 'error');
        else {
            c.utilizado = true;
            c.mercado_id = miMercado().id;
            await guardarBd();
            if (c.monto_donacion > 0) aviso(`¡Venta aceptada! El código ${c.codigo} fue canjeado y se acreditaron ${dinero(c.monto_donacion)} en tu Caja de Donaciones.`);
            else aviso(`¡Venta aceptada! El código ${c.codigo} fue canjeado con éxito.`);
        }
        ir('/escanear');
    };
    const form = document.getElementById('form-codigo');
    if (!form) return;
    form.onsubmit = (e) => { e.preventDefault(); ir('/escanear?codigo=' + encodeURIComponent(new FormData(form).get('codigo'))); };
    const estado = document.getElementById('estado-camara');
    const alLeer = async (texto) => { estado.textContent = 'Código detectado: ' + texto; await detenerCamara(); ir('/escanear?codigo=' + encodeURIComponent(texto.trim())); };
    const asegurar = () => { if (!lectorQr) lectorQr = new Html5Qrcode('lector-qr'); };
    document.getElementById('iniciar-camara').onclick = () => {
        asegurar(); estado.textContent = 'Solicitando acceso a la cámara...';
        lectorQr.start({ facingMode: 'environment' }, { fps: 10, qrbox: { width: 230, height: 230 } }, alLeer, () => { }).then(() => {
            estado.textContent = 'Cámara activa. Apuntá al código QR del cliente.';
            document.getElementById('iniciar-camara').style.display = 'none'; document.getElementById('detener-camara').style.display = 'inline-block';
        }).catch((err) => { estado.textContent = 'No se pudo iniciar la cámara (' + err + '). Subí una foto o ingresá el código.'; });
    };
    document.getElementById('detener-camara').onclick = async () => {
        await detenerCamara(); estado.textContent = 'Cámara detenida.';
        document.getElementById('iniciar-camara').style.display = 'inline-block'; document.getElementById('detener-camara').style.display = 'none';
    };
    document.getElementById('archivo-qr').onchange = (e) => {
        if (!e.target.files.length) return;
        asegurar(); estado.textContent = 'Analizando imagen...';
        lectorQr.scanFile(e.target.files[0], true).then(alLeer).catch(() => { estado.textContent = 'No se detectó un código QR válido en la imagen.'; });
    };
};

// ---------- Enrutador ----------
async function render() {
    await detenerCamara(); lectorQr = null;
    const hash = location.hash.replace(/^#/, '') || '/';
    const [ruta, consulta] = hash.split('?');
    const partes = ruta.split('/').filter(Boolean);
    const nombre = partes[0] || 'inicio';
    const params = new URLSearchParams(consulta || '');
    navegacion();
    const vista = vistas[nombre] || vistas.inicio;
    document.getElementById('contenido').innerHTML = vista(params, partes[1]);
    if (eventos[nombre] && document.getElementById('contenido').children.length) eventos[nombre](params, partes[1]);
}

async function iniciar() {
    document.getElementById('contenido').innerHTML = '<p style="text-align:center;margin-top:5rem;">Cargando datos desde Firebase...</p>';
    try { await cargarBd(); } catch (e) { document.getElementById('contenido').innerHTML = '<div class="alert alert-error">No se pudo conectar con Firebase. Revisá tu conexión a internet.</div>'; return; }
    cargarSesion();
    window.addEventListener('hashchange', async () => { try { await cargarBd(); cargarSesion(); } catch (e) { /* usa datos en memoria */ } render(); });
    render();
}

iniciar();
