import os
from datetime import datetime
import string
import random
from flask import Flask, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import LoginManager, login_required, current_user
from flask_mail import Mail
from werkzeug.utils import secure_filename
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

correo_instancia = Mail()


def crear_aplicacion():
    aplicacion = Flask(__name__)
    aplicacion.config['SECRET_KEY'] = 'neon-market-secret-key-123'
    aplicacion.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///market.db'
    aplicacion.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Directorio para subir imágenes
    carpeta_subidas = os.path.join(aplicacion.root_path, 'static', 'imagenes', 'productos')
    os.makedirs(carpeta_subidas, exist_ok=True)
    aplicacion.config['CARPETA_SUBIDAS'] = carpeta_subidas

    # Configuración de Flask-Mail (Modo simulado por defecto para evitar errores si no hay credenciales)
    aplicacion.config['MAIL_SERVER'] = 'smtp.gmail.com'
    aplicacion.config['MAIL_PORT'] = 587
    aplicacion.config['MAIL_USE_TLS'] = True
    aplicacion.config['MAIL_USERNAME'] = 'tu_correo@gmail.com'  # Reemplazar con credenciales reales
    aplicacion.config['MAIL_PASSWORD'] = 'tu_contraseña'        # Reemplazar con credenciales reales
    aplicacion.config['MAIL_SUPPRESS_SEND'] = True  # Puesto en True para que solo imprima en consola

    correo_instancia.init_app(aplicacion)
    db.init_app(aplicacion)

    gestor_sesion = LoginManager()
    gestor_sesion.login_view = 'autenticacion.iniciar_sesion'
    gestor_sesion.init_app(aplicacion)

    @gestor_sesion.user_loader
    def cargar_usuario(usuario_id):
        return Usuario.query.get(int(usuario_id))

    @aplicacion.context_processor
    def inyectar_usuario_actual():
        return dict(usuario_actual=current_user)

    # Registrar blueprints
    from auth import autenticacion_bp
    aplicacion.register_blueprint(autenticacion_bp, url_prefix='/autenticacion')

    @aplicacion.route('/')
    def inicio():
        return render_template('index.html')

    @aplicacion.route('/mercado')
    @login_required
    def panel_mercado():
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        todos_productos = Producto.query.all()

        # La lógica asume que el usuario tiene un mercado asociado
        mercado = current_user.mercados[0]
        precios_mercado = PrecioMercado.query.filter_by(mercado_id=mercado.id).all()

        # --- MÉTRICAS DE INTELIGENCIA DE NEGOCIO (BI) ---
        mes_actual = datetime.utcnow().month
        codigos = CodigoDescuento.query.filter_by(mercado_id=mercado.id).all()

        total_listas_ganadas = len(codigos)
        total_ingresos_potenciales = sum(c.monto_total for c in codigos)
        clientes_unicos = len(set(c.usuario_id for c in codigos))

        # Estadísticas mensuales
        codigos_mensuales = [c for c in codigos if c.fecha_creacion.month == mes_actual]
        listas_ganadas_mes = len(codigos_mensuales)
        ingresos_mes = sum(c.monto_total for c in codigos_mensuales)
        clientes_unicos_mes = len(set(c.usuario_id for c in codigos_mensuales))

        estadisticas_bi = {
            'total_listas_ganadas': total_listas_ganadas,
            'total_ingresos': total_ingresos_potenciales,
            'clientes_unicos': clientes_unicos,
            'listas_ganadas_mes': listas_ganadas_mes,
            'ingresos_mes': ingresos_mes,
            'clientes_unicos_mes': clientes_unicos_mes,
        }

        # --- CAJA DE DONACIONES DEL MERCADO ---
        total_recaudado_donaciones = round(
            sum((c.monto_donacion or 0.0) for c in codigos if c.utilizado and (c.monto_donacion or 0.0) > 0),
            2,
        )
        rendiciones_donacion = (
            RendicionDonacion.query
            .filter_by(mercado_id=mercado.id)
            .order_by(RendicionDonacion.fecha_rendicion.desc())
            .all()
        )
        total_rendido_donaciones = round(sum(r.monto for r in rendiciones_donacion), 2)
        saldo_caja_donaciones = max(0.0, round(total_recaudado_donaciones - total_rendido_donaciones, 2))

        caja_donaciones = {
            'total_recaudado': total_recaudado_donaciones,
            'total_rendido': total_rendido_donaciones,
            'saldo_pendiente': saldo_caja_donaciones,
        }

        return render_template(
            'panel_mercado.html',
            todos_productos=todos_productos,
            precios_mercado=precios_mercado,
            estadisticas_bi=estadisticas_bi,
            caja_donaciones=caja_donaciones,
            rendiciones_donacion=rendiciones_donacion,
        )

    @aplicacion.route('/mercado/rendir_donacion', methods=['POST'])
    @login_required
    def mercado_rendir_donacion():
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        mercado = current_user.mercados[0]
        entidad_destino = (request.form.get('entidad_destino') or '').strip()
        monto = request.form.get('monto', type=float)
        comprobante = (request.form.get('comprobante') or '').strip() or None

        if not entidad_destino:
            flash('Indicá la entidad beneficiaria de la donación.', 'error')
            return redirect(url_for('panel_mercado'))

        codigos = CodigoDescuento.query.filter_by(mercado_id=mercado.id, utilizado=True).all()
        total_recaudado = round(sum((c.monto_donacion or 0.0) for c in codigos if (c.monto_donacion or 0.0) > 0), 2)
        total_rendido = round(
            sum(r.monto for r in RendicionDonacion.query.filter_by(mercado_id=mercado.id).all()),
            2,
        )
        saldo_pendiente = max(0.0, round(total_recaudado - total_rendido, 2))

        if not monto or monto <= 0:
            flash('El monto a rendir debe ser mayor a $0.', 'error')
            return redirect(url_for('panel_mercado'))
        if monto > saldo_pendiente + 0.001:
            flash(f'No podés rendir más que el saldo disponible en caja (${saldo_pendiente:.2f}).', 'error')
            return redirect(url_for('panel_mercado'))

        nueva_rendicion = RendicionDonacion(
            mercado_id=mercado.id,
            entidad_destino=entidad_destino,
            monto=round(monto, 2),
            comprobante=comprobante,
        )
        db.session.add(nueva_rendicion)
        db.session.commit()
        flash(f'¡Rendición registrada! Se destinaron ${nueva_rendicion.monto:.2f} a "{entidad_destino}".', 'success')
        return redirect(url_for('panel_mercado'))

    @aplicacion.route('/mercado/actualizar_precio', methods=['POST'])
    @login_required
    def mercado_actualizar_precio():
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        modo_producto = request.form.get('modo_producto')
        precio = request.form.get('precio')
        stock = request.form.get('stock', 100, type=int)

        mercado = current_user.mercados[0]

        if modo_producto == 'existente':
            producto_id = request.form.get('producto_id')
            if not producto_id:
                flash('Debe seleccionar un producto.', 'error')
                return redirect(url_for('panel_mercado'))
        else:
            nuevo_nombre = request.form.get('nuevo_nombre_producto')
            nueva_categoria = request.form.get('nueva_categoria_producto')
            archivo_imagen = request.files.get('nueva_imagen_producto')

            if not nuevo_nombre or not nueva_categoria:
                flash('Nombre y categoría son requeridos para un nuevo producto.', 'error')
                return redirect(url_for('panel_mercado'))

            url_imagen = None
            if archivo_imagen and archivo_imagen.filename != '':
                nombre_archivo = secure_filename(archivo_imagen.filename)
                ruta_guardado = os.path.join(current_app.config['CARPETA_SUBIDAS'], nombre_archivo)
                archivo_imagen.save(ruta_guardado)
                url_imagen = f'imagenes/productos/{nombre_archivo}'

            nuevo_producto = Producto(nombre=nuevo_nombre, categoria=nueva_categoria, url_imagen=url_imagen)
            db.session.add(nuevo_producto)
            db.session.flush()  # Para obtener el ID autogenerado
            producto_id = nuevo_producto.id

        # Comprobar si el precio ya existe para ese mercado
        precio_mercado = PrecioMercado.query.filter_by(mercado_id=mercado.id, producto_id=producto_id).first()
        if precio_mercado:
            precio_mercado.precio = float(precio)
            precio_mercado.stock = stock
            precio_mercado.ultima_actualizacion = datetime.utcnow()
        else:
            nuevo_precio = PrecioMercado(
                mercado_id=mercado.id,
                producto_id=producto_id,
                precio=float(precio),
                stock=stock,
            )
            db.session.add(nuevo_precio)

        db.session.commit()
        flash('Precio y producto actualizados correctamente', 'success')
        return redirect(url_for('panel_mercado'))

    @aplicacion.route('/mercado/editar_producto/<int:precio_mercado_id>', methods=['POST'])
    @login_required
    def mercado_editar_producto(precio_mercado_id):
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        mercado = current_user.mercados[0]
        precio_mercado = PrecioMercado.query.get_or_404(precio_mercado_id)

        if precio_mercado.mercado_id != mercado.id:
            flash('No tienes permiso para editar este registro.', 'error')
            return redirect(url_for('panel_mercado'))

        nuevo_producto_id = request.form.get('producto_id', type=int)
        nuevo_nombre = request.form.get('nombre_producto', '').strip()
        nuevo_precio = request.form.get('precio', type=float)
        nuevo_stock = request.form.get('stock', type=int)

        producto = precio_mercado.producto
        producto_id_anterior = producto.id

        if not nuevo_nombre or nuevo_precio is None or nuevo_stock is None or not nuevo_producto_id:
            flash('Todos los campos (ID, Nombre, Precio y Stock) son obligatorios.', 'error')
            return redirect(url_for('panel_mercado'))

        # Si el usuario modificó el ID del producto, validar que no esté ocupado
        if nuevo_producto_id != producto_id_anterior:
            producto_existente = Producto.query.get(nuevo_producto_id)
            if producto_existente:
                flash(f'El ID de producto {nuevo_producto_id} ya está en uso por "{producto_existente.nombre}".', 'error')
                return redirect(url_for('panel_mercado'))

            # Actualizar referencias al nuevo ID de producto
            PrecioMercado.query.filter_by(producto_id=producto_id_anterior).update({'producto_id': nuevo_producto_id})
            ItemListaCompras.query.filter_by(producto_id=producto_id_anterior).update({'producto_id': nuevo_producto_id})
            producto.id = nuevo_producto_id

        producto.nombre = nuevo_nombre
        precio_mercado.precio = nuevo_precio
        precio_mercado.stock = nuevo_stock
        precio_mercado.ultima_actualizacion = datetime.utcnow()

        db.session.commit()
        flash('Producto actualizado correctamente (ID, nombre, precio y stock).', 'success')
        return redirect(url_for('panel_mercado'))

    @aplicacion.route('/mercado/escanear')
    @login_required
    def mercado_escanear():
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        mercado = current_user.mercados[0]
        codigo_texto = request.args.get('codigo', '').strip()
        codigo_escaneado = None
        items_pedido = []
        subtotal = 0.0
        monto_descuento = 0.0
        total_final = 0.0
        monto_donacion = 0.0
        total_cobrar_caja = 0.0
        usuario_comprador = None

        if codigo_texto:
            codigo_escaneado = CodigoDescuento.query.filter(
                db.func.upper(CodigoDescuento.codigo) == codigo_texto.upper()
            ).first()
            if not codigo_escaneado:
                flash(f'No se encontró ningún pedido con el código "{codigo_texto}".', 'error')
            else:
                usuario_comprador = Usuario.query.get(codigo_escaneado.usuario_id)
                mercado_objetivo_id = codigo_escaneado.mercado_id or mercado.id

                if codigo_escaneado.lista_compras:
                    for item in codigo_escaneado.lista_compras.items:
                        precio_mercado = PrecioMercado.query.filter_by(
                            mercado_id=mercado_objetivo_id,
                            producto_id=item.producto_id,
                        ).first()
                        precio_unitario = precio_mercado.precio if precio_mercado else 0.0
                        total_linea = precio_unitario * item.cantidad
                        subtotal += total_linea
                        items_pedido.append({
                            'nombre': item.producto.nombre,
                            'categoria': item.producto.categoria,
                            'cantidad': item.cantidad,
                            'precio_unitario': precio_unitario,
                            'total_linea': total_linea,
                        })

                if subtotal == 0.0 and codigo_escaneado.monto_total > 0:
                    subtotal = codigo_escaneado.monto_total

                monto_descuento = subtotal * (codigo_escaneado.porcentaje_descuento / 100.0)
                total_final = subtotal - monto_descuento
                monto_donacion = float(codigo_escaneado.monto_donacion or 0.0)
                total_cobrar_caja = total_final + monto_donacion

        return render_template(
            'escanear_codigo.html',
            mercado=mercado,
            codigo_texto=codigo_texto,
            codigo_escaneado=codigo_escaneado,
            usuario_comprador=usuario_comprador,
            items_pedido=items_pedido,
            subtotal=subtotal,
            monto_descuento=monto_descuento,
            total_final=total_final,
            monto_donacion=monto_donacion,
            total_cobrar_caja=total_cobrar_caja,
        )

    @aplicacion.route('/mercado/escanear/confirmar/<int:codigo_id>', methods=['POST'])
    @login_required
    def mercado_confirmar_codigo(codigo_id):
        if current_user.rol != 'mercado':
            return redirect(url_for('inicio'))

        codigo = CodigoDescuento.query.get_or_404(codigo_id)
        if codigo.utilizado:
            flash(f'El código {codigo.codigo} ya había sido utilizado anteriormente.', 'error')
        else:
            mercado = current_user.mercados[0]
            codigo.utilizado = True
            codigo.mercado_id = mercado.id
            db.session.commit()
            if codigo.monto_donacion and codigo.monto_donacion > 0:
                flash(
                    f'¡Venta aceptada! El código {codigo.codigo} fue canjeado y se acreditaron ${codigo.monto_donacion:.2f} en tu Caja de Donaciones.',
                    'success',
                )
            else:
                flash(f'¡Venta aceptada! El código {codigo.codigo} fue canjeado con éxito.', 'success')

        return redirect(url_for('mercado_escanear'))

    @aplicacion.route('/cliente')
    @login_required
    def cliente_inicio():
        if current_user.rol != 'cliente':
            return redirect(url_for('inicio'))

        mes_actual = datetime.utcnow().month
        codigos = CodigoDescuento.query.filter_by(usuario_id=current_user.id).all()

        ahorro_mensual = 0.0
        total_donado = 0.0
        total_km_ahorrados = 0
        total_tiempo_ahorrado = 0

        for codigo in codigos:
            if codigo.fecha_creacion.month == mes_actual:
                ahorro_mensual += codigo.monto_ahorro
                total_donado += codigo.monto_donacion
                total_km_ahorrados += 5
                total_tiempo_ahorrado += 30

        return render_template(
            'cliente_inicio.html',
            ahorro_mensual=ahorro_mensual,
            total_km_ahorrados=total_km_ahorrados,
            total_tiempo_ahorrado=total_tiempo_ahorrado,
            total_donado=total_donado,
        )

    @aplicacion.route('/cliente/pedidos')
    @login_required
    def cliente_pedidos():
        if current_user.rol != 'cliente':
            return redirect(url_for('inicio'))

        codigos_descuento = (
            CodigoDescuento.query.filter_by(usuario_id=current_user.id)
            .order_by(CodigoDescuento.fecha_creacion.desc())
            .all()
        )
        return render_template('cliente_pedidos.html', codigos_descuento=codigos_descuento)

    @aplicacion.route('/cliente/tienda')
    @login_required
    def cliente_tienda():
        if current_user.rol != 'cliente':
            return redirect(url_for('inicio'))

        consulta = request.args.get('consulta', '')

        if consulta:
            productos = Producto.query.filter(
                Producto.nombre.ilike(f'%{consulta}%') | Producto.categoria.ilike(f'%{consulta}%')
            ).all()
        else:
            productos = Producto.query.all()

        # Obtener o crear lista de compras activa (la que aún no tiene código de descuento)
        lista_activa = (
            ListaCompras.query.filter_by(usuario_id=current_user.id)
            .order_by(ListaCompras.id.desc())
            .first()
        )
        if not lista_activa or len(lista_activa.codigos_descuento) > 0:
            lista_activa = ListaCompras(usuario_id=current_user.id, nombre="Mi Lista")
            db.session.add(lista_activa)
            db.session.commit()

        # Lógica de comparación de canasta completa: sumar totales por mercado
        totales_mercados = []
        if lista_activa.items:
            mercados = Mercado.query.all()
            for mercado in mercados:
                total = 0.0
                tiene_todos_items = True
                for item in lista_activa.items:
                    precio_mercado = PrecioMercado.query.filter_by(
                        mercado_id=mercado.id,
                        producto_id=item.producto_id,
                    ).first()
                    if precio_mercado:
                        total += precio_mercado.precio * item.cantidad
                    else:
                        tiene_todos_items = False
                        break
                if tiene_todos_items:
                    totales_mercados.append({'nombre_mercado': mercado.nombre, 'total': total})

            # Ordenar del más barato al más caro
            totales_mercados.sort(key=lambda x: x['total'])

        return render_template(
            'cliente_tienda.html',
            productos=productos,
            lista_activa=lista_activa,
            totales_mercados=totales_mercados,
        )

    @aplicacion.route('/cliente/agregar', methods=['POST'])
    @login_required
    def cliente_agregar_a_lista():
        if current_user.rol != 'cliente':
            return redirect(url_for('inicio'))

        producto_id = request.form.get('producto_id')
        cantidad = int(request.form.get('cantidad', 1))

        lista_activa = (
            ListaCompras.query.filter_by(usuario_id=current_user.id)
            .order_by(ListaCompras.id.desc())
            .first()
        )

        # Comprobar si el artículo ya existe en la lista activa
        item_existente = ItemListaCompras.query.filter_by(
            lista_id=lista_activa.id,
            producto_id=producto_id,
        ).first()
        if item_existente:
            item_existente.cantidad += cantidad
        else:
            nuevo_item = ItemListaCompras(
                lista_id=lista_activa.id,
                producto_id=producto_id,
                cantidad=cantidad,
            )
            db.session.add(nuevo_item)

        db.session.commit()
        flash('Producto agregado a la lista!', 'success')
        return redirect(url_for('cliente_tienda'))

    @aplicacion.route('/cliente/eliminar/<int:item_id>', methods=['POST'])
    @login_required
    def cliente_eliminar_item(item_id):
        item = ItemListaCompras.query.get(item_id)
        if item and item.lista_compras.usuario_id == current_user.id:
            db.session.delete(item)
            db.session.commit()
        return redirect(url_for('cliente_tienda'))

    @aplicacion.route('/cliente/confirmar', methods=['POST'])
    @login_required
    def cliente_confirmar_lista():
        lista_activa = (
            ListaCompras.query.filter_by(usuario_id=current_user.id)
            .order_by(ListaCompras.id.desc())
            .first()
        )
        if lista_activa and lista_activa.items:
            # Calcular ahorros comparando todos los mercados con canasta completa
            mercados = Mercado.query.all()
            totales = []
            for mercado in mercados:
                total_mercado = 0.0
                tiene_todos = True
                for item in lista_activa.items:
                    precio_mercado = PrecioMercado.query.filter_by(
                        mercado_id=mercado.id,
                        producto_id=item.producto_id,
                    ).first()
                    if precio_mercado:
                        total_mercado += precio_mercado.precio * item.cantidad
                    else:
                        tiene_todos = False
                        break
                if tiene_todos:
                    totales.append({'mercado_id': mercado.id, 'total': total_mercado})

            ahorro = 0.0
            total_mas_barato = min([x['total'] for x in totales]) if totales else 0.0
            mercado_mas_barato_id = next(
                (x['mercado_id'] for x in totales if x['total'] == total_mas_barato),
                None,
            )

            if len(totales) >= 2:
                ahorro = max([x['total'] for x in totales]) - min([x['total'] for x in totales])

            # Generar código único de descuento
            codigo_texto = 'MaipuAhorra-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            nuevo_codigo = CodigoDescuento(
                codigo=codigo_texto,
                usuario_id=current_user.id,
                lista_id=lista_activa.id,
                mercado_id=mercado_mas_barato_id,
                porcentaje_descuento=10.0,
                monto_ahorro=ahorro,
                monto_total=total_mas_barato,
            )
            db.session.add(nuevo_codigo)
            db.session.commit()
            flash(f'¡Lista confirmada! Tu código es {codigo_texto}', 'success')
            return redirect(url_for('cliente_ver_codigo', codigo_id=nuevo_codigo.id))

        return redirect(url_for('cliente_tienda'))

    @aplicacion.route('/cliente/codigo/<int:codigo_id>')
    @login_required
    def cliente_ver_codigo(codigo_id):
        codigo = CodigoDescuento.query.get_or_404(codigo_id)
        if codigo.usuario_id != current_user.id:
            return redirect(url_for('cliente_inicio'))

        return render_template('codigo_descuento.html', codigo=codigo)

    @aplicacion.route('/cliente/donar/<int:codigo_id>', methods=['POST'])
    @login_required
    def cliente_donar(codigo_id):
        codigo = CodigoDescuento.query.get_or_404(codigo_id)
        if codigo.usuario_id != current_user.id:
            return redirect(url_for('cliente_inicio'))

        tipo_donacion = request.form.get('tipo_donacion')
        if tipo_donacion == 'ahorro':
            codigo.monto_donacion = codigo.monto_ahorro
        elif tipo_donacion == 'personalizado':
            monto_personalizado = request.form.get('monto_personalizado', 0.0, type=float)
            codigo.monto_donacion = monto_personalizado

        db.session.commit()
        flash(f'¡Gracias por tu donación de ${codigo.monto_donacion:.2f}!', 'success')
        return redirect(url_for('cliente_ver_codigo', codigo_id=codigo.id))

    with aplicacion.app_context():
        db.create_all()

    from firebase_sync import inicializar_sincronizacion_firebase, traer_de_firebase, enviar_a_firebase
    inicializar_sincronizacion_firebase(aplicacion)

    @aplicacion.route('/api/sincronizar', methods=['POST'])
    def sincronizacion_nube_manual():
        descargado = traer_de_firebase()
        subido = enviar_a_firebase()
        return jsonify({'estado': 'ok', 'descargado': descargado, 'subido': subido})

    return aplicacion


aplicacion = crear_aplicacion()

if __name__ == '__main__':
    aplicacion.run(debug=True)
