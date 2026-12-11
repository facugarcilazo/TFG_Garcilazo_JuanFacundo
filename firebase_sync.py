import os
import json
import urllib.request
from datetime import datetime
from models import (
    db,
    Usuario,
    Mercado,
    Producto,
    PrecioMercado,
    ListaCompras,
    ItemListaCompras,
    CodigoDescuento,
    RendicionDonacion,
)

# URL de tu base de datos exclusiva de Firebase Realtime Database para Maipú Ahorra
URL_BASE_FIREBASE = os.environ.get(
    "URL_BASE_FIREBASE",
    os.environ.get("FIREBASE_DB_URL", "https://maipu-ahorra-default-rtdb.firebaseio.com")
).rstrip("/")
NODO_FIREBASE = "maipu_ahorra_bd"

_esta_restaurando = False


def _analizar_fecha(valor):
    if not valor:
        return datetime.utcnow()
    try:
        return datetime.fromisoformat(valor)
    except Exception:
        return datetime.utcnow()


def _normalizar_rol(valor_rol):
    if valor_rol == "market":
        return "mercado"
    if valor_rol == "client":
        return "cliente"
    return valor_rol or "cliente"


def exportar_bd_a_diccionario():
    """Serializa todas las tablas de SQLite a un diccionario JSON para Firebase."""
    return {
        "actualizado_en": datetime.utcnow().isoformat(),
        "usuarios": [
            {
                "id": u.id,
                "nombre_usuario": u.nombre_usuario,
                "correo": u.correo,
                "contrasena": u.contrasena,
                "rol": u.rol,
                "esta_verificado": bool(u.esta_verificado),
            }
            for u in Usuario.query.order_by(Usuario.id).all()
        ],
        "mercados": [
            {
                "id": m.id,
                "nombre": m.nombre,
                "direccion": m.direccion,
                "usuario_id": m.usuario_id,
            }
            for m in Mercado.query.order_by(Mercado.id).all()
        ],
        "productos": [
            {
                "id": p.id,
                "nombre": p.nombre,
                "categoria": p.categoria,
                "url_imagen": p.url_imagen,
            }
            for p in Producto.query.order_by(Producto.id).all()
        ],
        "precios_mercado": [
            {
                "id": pm.id,
                "mercado_id": pm.mercado_id,
                "producto_id": pm.producto_id,
                "precio": pm.precio,
                "stock": getattr(pm, "stock", 100),
                "ultima_actualizacion": pm.ultima_actualizacion.isoformat() if pm.ultima_actualizacion else None,
            }
            for pm in PrecioMercado.query.order_by(PrecioMercado.id).all()
        ],
        "listas_compras": [
            {
                "id": lc.id,
                "usuario_id": lc.usuario_id,
                "nombre": lc.nombre,
                "fecha_creacion": lc.fecha_creacion.isoformat() if lc.fecha_creacion else None,
            }
            for lc in ListaCompras.query.order_by(ListaCompras.id).all()
        ],
        "items_lista_compras": [
            {
                "id": item.id,
                "lista_id": item.lista_id,
                "producto_id": item.producto_id,
                "cantidad": item.cantidad,
            }
            for item in ItemListaCompras.query.order_by(ItemListaCompras.id).all()
        ],
        "codigos_descuento": [
            {
                "id": cd.id,
                "codigo": cd.codigo,
                "usuario_id": cd.usuario_id,
                "lista_id": cd.lista_id,
                "mercado_id": cd.mercado_id,
                "porcentaje_descuento": cd.porcentaje_descuento,
                "fecha_creacion": cd.fecha_creacion.isoformat() if cd.fecha_creacion else None,
                "utilizado": bool(cd.utilizado),
                "monto_ahorro": cd.monto_ahorro,
                "monto_donacion": cd.monto_donacion,
                "monto_total": cd.monto_total,
            }
            for cd in CodigoDescuento.query.order_by(CodigoDescuento.id).all()
        ],
        "rendiciones_donacion": [
            {
                "id": rd.id,
                "mercado_id": rd.mercado_id,
                "entidad_destino": rd.entidad_destino,
                "monto": rd.monto,
                "comprobante": rd.comprobante,
                "fecha_rendicion": rd.fecha_rendicion.isoformat() if rd.fecha_rendicion else None,
            }
            for rd in RendicionDonacion.query.order_by(RendicionDonacion.id).all()
        ],
    }


def enviar_a_firebase():
    """Envía el estado completo de SQLite a Firebase Realtime Database."""
    if not URL_BASE_FIREBASE or _esta_restaurando:
        return False
    try:
        carga_datos = exportar_bd_a_diccionario()
        bytes_datos = json.dumps(carga_datos).encode("utf-8")
        url = f"{URL_BASE_FIREBASE}/{NODO_FIREBASE}.json"
        peticion = urllib.request.Request(
            url,
            data=bytes_datos,
            headers={"Content-Type": "application/json"},
            method="PUT",
        )
        with urllib.request.urlopen(peticion, timeout=6) as respuesta:
            return respuesta.status == 200
    except Exception as error:
        print(f"[Sincronización Firebase] Aviso: No se pudo respaldar en la nube ({error})")
        return False


def traer_de_firebase():
    """Descarga los datos respaldados en Firebase y sincroniza SQLite al iniciar la aplicación."""
    global _esta_restaurando
    if not URL_BASE_FIREBASE:
        return False

    try:
        url = f"{URL_BASE_FIREBASE}/{NODO_FIREBASE}.json"
        peticion = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(peticion, timeout=6) as respuesta:
            if respuesta.status != 200:
                return False
            crudo = respuesta.read().decode("utf-8")
            datos_nube = json.loads(crudo) if crudo else None
    except Exception as error:
        print(f"[Sincronización Firebase] Aviso: Sin conexión inicial a Firebase ({error})")
        return False

    # Si no hay respaldo en la nube todavía, subimos la base de datos local actual
    lista_productos = (datos_nube.get("productos") or datos_nube.get("products")) if isinstance(datos_nube, dict) else None
    if not datos_nube or not isinstance(datos_nube, dict) or not lista_productos:
        if Producto.query.count() > 0:
            enviar_a_firebase()
        return False

    _esta_restaurando = True
    try:
        # Sincronizar Usuarios
        for datos_u in (datos_nube.get("usuarios") or datos_nube.get("users") or []):
            if not datos_u:
                continue
            usuario = Usuario.query.get(datos_u["id"])
            if not usuario:
                usuario = Usuario(id=datos_u["id"])
                db.session.add(usuario)
            usuario.nombre_usuario = datos_u.get("nombre_usuario", datos_u.get("username"))
            usuario.correo = datos_u.get("correo", datos_u.get("email"))
            usuario.contrasena = datos_u.get("contrasena", datos_u.get("password"))
            usuario.rol = _normalizar_rol(datos_u.get("rol", datos_u.get("role", "cliente")))
            usuario.esta_verificado = bool(datos_u.get("esta_verificado", datos_u.get("is_verified", False)))

        # Sincronizar Mercados
        for datos_m in (datos_nube.get("mercados") or datos_nube.get("markets") or []):
            if not datos_m:
                continue
            mercado = Mercado.query.get(datos_m["id"])
            if not mercado:
                mercado = Mercado(id=datos_m["id"])
                db.session.add(mercado)
            mercado.nombre = datos_m.get("nombre", datos_m.get("name"))
            mercado.direccion = datos_m.get("direccion", datos_m.get("address"))
            mercado.usuario_id = datos_m.get("usuario_id", datos_m.get("user_id"))

        # Sincronizar Productos
        for datos_p in lista_productos:
            if not datos_p:
                continue
            producto = Producto.query.get(datos_p["id"])
            if not producto:
                producto = Producto(id=datos_p["id"])
                db.session.add(producto)
            producto.nombre = datos_p.get("nombre", datos_p.get("name"))
            producto.categoria = datos_p.get("categoria", datos_p.get("category"))
            producto.url_imagen = datos_p.get("url_imagen", datos_p.get("image_url"))

        # Sincronizar Precios y Stock de Mercados
        for datos_pm in (datos_nube.get("precios_mercado") or datos_nube.get("market_prices") or []):
            if not datos_pm:
                continue
            pm = PrecioMercado.query.get(datos_pm["id"])
            if not pm:
                pm = PrecioMercado(id=datos_pm["id"])
                db.session.add(pm)
            pm.mercado_id = datos_pm.get("mercado_id", datos_pm.get("market_id"))
            pm.producto_id = datos_pm.get("producto_id", datos_pm.get("product_id"))
            pm.precio = float(datos_pm.get("precio", datos_pm.get("price", 0.0)))
            pm.stock = int(datos_pm.get("stock", 100))
            pm.ultima_actualizacion = _analizar_fecha(
                datos_pm.get("ultima_actualizacion", datos_pm.get("last_updated"))
            )

        # Sincronizar Listas de Compras
        for datos_lc in (datos_nube.get("listas_compras") or datos_nube.get("shopping_lists") or []):
            if not datos_lc:
                continue
            lc = ListaCompras.query.get(datos_lc["id"])
            if not lc:
                lc = ListaCompras(id=datos_lc["id"])
                db.session.add(lc)
            lc.usuario_id = datos_lc.get("usuario_id", datos_lc.get("user_id"))
            lc.nombre = datos_lc.get("nombre", datos_lc.get("name"))
            lc.fecha_creacion = _analizar_fecha(datos_lc.get("fecha_creacion", datos_lc.get("created_at")))

        # Sincronizar Ítems de Listas de Compras
        items_nube = [i for i in (datos_nube.get("items_lista_compras") or datos_nube.get("shopping_list_items") or []) if i]
        ids_items_nube = {i["id"] for i in items_nube}
        for item_existente in ItemListaCompras.query.all():
            if item_existente.id not in ids_items_nube:
                db.session.delete(item_existente)
        for datos_item in items_nube:
            item = ItemListaCompras.query.get(datos_item["id"])
            if not item:
                item = ItemListaCompras(id=datos_item["id"])
                db.session.add(item)
            item.lista_id = datos_item.get("lista_id", datos_item.get("list_id"))
            item.producto_id = datos_item.get("producto_id", datos_item.get("product_id"))
            item.cantidad = int(datos_item.get("cantidad", datos_item.get("quantity", 1)))

        # Sincronizar Códigos de Descuento
        for datos_cd in (datos_nube.get("codigos_descuento") or datos_nube.get("discount_codes") or []):
            if not datos_cd:
                continue
            cd = CodigoDescuento.query.get(datos_cd["id"])
            if not cd:
                cd = CodigoDescuento(id=datos_cd["id"])
                db.session.add(cd)
            cd.codigo = datos_cd.get("codigo", datos_cd.get("code"))
            cd.usuario_id = datos_cd.get("usuario_id", datos_cd.get("user_id"))
            cd.lista_id = datos_cd.get("lista_id", datos_cd.get("list_id"))
            cd.mercado_id = datos_cd.get("mercado_id", datos_cd.get("market_id"))
            cd.porcentaje_descuento = float(datos_cd.get("porcentaje_descuento", datos_cd.get("discount_percentage", 10.0)))
            cd.fecha_creacion = _analizar_fecha(datos_cd.get("fecha_creacion", datos_cd.get("created_at")))
            cd.utilizado = bool(datos_cd.get("utilizado", datos_cd.get("used", False)))
            cd.monto_ahorro = float(datos_cd.get("monto_ahorro", datos_cd.get("savings_amount", 0.0)))
            cd.monto_donacion = float(datos_cd.get("monto_donacion", datos_cd.get("donation_amount", 0.0)))
            cd.monto_total = float(datos_cd.get("monto_total", datos_cd.get("total_amount", 0.0)))

        # Sincronizar Rendiciones de Donaciones
        for datos_rd in (datos_nube.get("rendiciones_donacion") or []):
            if not datos_rd:
                continue
            rd = RendicionDonacion.query.get(datos_rd["id"])
            if not rd:
                rd = RendicionDonacion(id=datos_rd["id"])
                db.session.add(rd)
            rd.mercado_id = datos_rd.get("mercado_id")
            rd.entidad_destino = datos_rd.get("entidad_destino", "")
            rd.monto = float(datos_rd.get("monto", 0.0))
            rd.comprobante = datos_rd.get("comprobante")
            rd.fecha_rendicion = _analizar_fecha(datos_rd.get("fecha_rendicion"))

        db.session.commit()
        print("[Sincronización Firebase] Datos sincronizados desde Firebase Realtime Database.")
        return True
    except Exception as error:
        db.session.rollback()
        print(f"[Sincronización Firebase] Error restaurando datos desde Firebase: {error}")
        return False
    finally:
        _esta_restaurando = False


def inicializar_sincronizacion_firebase(aplicacion):
    """Sincroniza con Firebase al iniciar y tras cada petición que modifique datos."""
    @aplicacion.after_request
    def _sincronizar_despues_de_peticion(respuesta):
        from flask import request
        if request.method in ('POST', 'PUT', 'DELETE') and respuesta.status_code in (200, 302):
            if not _esta_restaurando:
                enviar_a_firebase()
        return respuesta

    with aplicacion.app_context():
        traer_de_firebase()
