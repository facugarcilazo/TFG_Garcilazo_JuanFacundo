from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class Usuario(UserMixin, db.Model):
    """
    Maneja tanto Clientes como Dueños de Mercado.
    rol puede ser 'cliente' o 'mercado'.
    """
    __tablename__ = 'usuario'

    id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(80), unique=True, nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    contrasena = db.Column(db.String(120), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default='cliente')
    esta_verificado = db.Column(db.Boolean, default=False)

    # Relaciones
    mercados = db.relationship('Mercado', backref='dueno', lazy=True)
    listas_compras = db.relationship('ListaCompras', backref='usuario', lazy=True)


class Mercado(db.Model):
    """
    Detalles del mercado vinculados a un Usuario dueño.
    """
    __tablename__ = 'mercado'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

    precios = db.relationship('PrecioMercado', backref='mercado', lazy=True)
    codigos_descuento = db.relationship('CodigoDescuento', backref='mercado', lazy=True)
    rendiciones_donacion = db.relationship('RendicionDonacion', backref='mercado', lazy=True)


class Producto(db.Model):
    """
    Catálogo global de artículos.
    """
    __tablename__ = 'producto'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    url_imagen = db.Column(db.String(300), nullable=True)

    precios = db.relationship('PrecioMercado', backref='producto', lazy=True)


class PrecioMercado(db.Model):
    """
    Tabla de asociación que mapea mercados con productos, precios y stock específicos.
    """
    __tablename__ = 'precio_mercado'

    id = db.Column(db.Integer, primary_key=True)
    mercado_id = db.Column(db.Integer, db.ForeignKey('mercado.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('producto.id'), nullable=False)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=100, nullable=False)
    ultima_actualizacion = db.Column(db.DateTime, default=datetime.utcnow)


class ListaCompras(db.Model):
    """
    Lista de productos guardada por el cliente.
    """
    __tablename__ = 'lista_compras'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('ItemListaCompras', backref='lista_compras', lazy=True, cascade="all, delete-orphan")
    codigos_descuento = db.relationship('CodigoDescuento', backref='lista_compras', lazy=True)


class ItemListaCompras(db.Model):
    """
    Artículos dentro de una lista de compras.
    """
    __tablename__ = 'item_lista_compras'

    id = db.Column(db.Integer, primary_key=True)
    lista_id = db.Column(db.Integer, db.ForeignKey('lista_compras.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('producto.id'), nullable=False)
    cantidad = db.Column(db.Integer, default=1)

    producto = db.relationship('Producto')


class CodigoDescuento(db.Model):
    """
    Código único generado cuando se confirma una lista.
    """
    __tablename__ = 'codigo_descuento'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    lista_id = db.Column(db.Integer, db.ForeignKey('lista_compras.id'), nullable=False)
    mercado_id = db.Column(db.Integer, db.ForeignKey('mercado.id'), nullable=True)
    porcentaje_descuento = db.Column(db.Float, default=5.0)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    utilizado = db.Column(db.Boolean, default=False)
    monto_ahorro = db.Column(db.Float, default=0.0)
    monto_donacion = db.Column(db.Float, default=0.0)
    monto_total = db.Column(db.Float, default=0.0)


class RendicionDonacion(db.Model):
    """
    Registro de entrega o transferencia de fondos desde la Caja de Donaciones
    de un mercado hacia una entidad beneficiaria.
    """
    __tablename__ = 'rendicion_donacion'

    id = db.Column(db.Integer, primary_key=True)
    mercado_id = db.Column(db.Integer, db.ForeignKey('mercado.id'), nullable=False)
    entidad_destino = db.Column(db.String(150), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    comprobante = db.Column(db.String(100), nullable=True)
    fecha_rendicion = db.Column(db.DateTime, default=datetime.utcnow)
