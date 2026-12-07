import random
from werkzeug.security import generate_password_hash
from app import aplicacion, db
from models import Producto, Usuario, Mercado, PrecioMercado


def sembrar_datos():
    with aplicacion.app_context():
        catalogo = [
            ("Leche Entera 1L", "Lácteos", "imagenes/productos/leche.jpg"),
            ("Pan de Molde", "Panadería", "imagenes/productos/pan.jpg"),
            ("Huevos Docena", "Lácteos", "imagenes/productos/huevos.jpg"),
            ("Coca Cola 2L", "Bebidas", "imagenes/productos/coca.jpg"),
            ("Arroz 1kg", "Despensa", "imagenes/productos/arroz.jpg"),
            ("Fideos Spaghetti 500g", "Despensa", "imagenes/productos/fideos.jpg"),
            ("Detergente Liquido 3L", "Limpieza", "imagenes/productos/detergente.jpg"),
            ("Papel Higiénico 4u", "Limpieza", "imagenes/productos/papel.jpg"),
            ("Manzanas 1kg", "Frutas", "imagenes/productos/manzanas.jpg"),
            ("Carne Picada 1kg", "Carnicería", "imagenes/productos/carne.jpg"),
            ("Yerba Mate 1kg", "Despensa", "imagenes/productos/yerba.jpg"),
            ("Aceite de Girasol 1.5L", "Despensa", "imagenes/productos/aceite.jpg"),
            ("Harina de Trigo 000 1kg", "Despensa", "imagenes/productos/harina.jpg"),
            ("Azúcar Blanca 1kg", "Despensa", "imagenes/productos/azucar.jpg"),
            ("Dulce de Leche 400g", "Lácteos", "imagenes/productos/dulce_de_leche.jpg"),
            ("Queso Cremoso 1kg", "Lácteos", "imagenes/productos/queso_cremoso.jpg"),
            ("Pollo Entero 1kg", "Carnicería", "imagenes/productos/pollo.jpg"),
            ("Asado de Tira 1kg", "Carnicería", "imagenes/productos/asado.jpg"),
            ("Puré de Tomate 520g", "Despensa", "imagenes/productos/pure_tomate.jpg"),
            ("Galletitas de Agua 300g", "Panadería", "imagenes/productos/galletitas.jpg"),
            ("Papa Negra 1kg", "Verdulería", "imagenes/productos/papa.jpg"),
            ("Lavandina 1L", "Limpieza", "imagenes/productos/lavandina.jpg"),
        ]

        productos_agregados = 0
        for nombre, categoria, url_imagen in catalogo:
            existente = Producto.query.filter_by(nombre=nombre).first()
            if not existente:
                db.session.add(Producto(nombre=nombre, categoria=categoria, url_imagen=url_imagen))
                productos_agregados += 1
            else:
                existente.url_imagen = url_imagen
        db.session.commit()
        if productos_agregados > 0:
            print(f"Se agregaron {productos_agregados} productos nuevos al catálogo.")

        if Usuario.query.filter_by(correo='mercadoeco+@prueba.com').count() == 0:
            print("Creando mercados de ejemplo...")
            contrasena_hasheada = generate_password_hash('12345', method='pbkdf2:sha256')

            # Mercado Eco+
            usuario_mercado1 = Usuario(
                nombre_usuario='mercadoeco+',
                correo='mercadoeco+@prueba.com',
                contrasena=contrasena_hasheada,
                rol='mercado',
                esta_verificado=True,
            )
            db.session.add(usuario_mercado1)

            # Mercado Toto
            usuario_mercado2 = Usuario(
                nombre_usuario='mercadototo',
                correo='mercadototo@prueba.com',
                contrasena=contrasena_hasheada,
                rol='mercado',
                esta_verificado=True,
            )
            db.session.add(usuario_mercado2)

            db.session.commit()

            mercado1 = Mercado(nombre="Mercado Eco+", direccion="Av. Central 456", dueno=usuario_mercado1)
            mercado2 = Mercado(nombre="Mercado Toto", direccion="Calle Principal 789", dueno=usuario_mercado2)
            db.session.add_all([mercado1, mercado2])
            db.session.commit()
            print("Mercados de ejemplo creados (contraseña: 12345)")

        # Asegurar que todos los mercados tengan precios para todos los productos del catálogo
        todos_mercados = Mercado.query.all()
        todos_productos = Producto.query.all()
        precios_agregados = 0
        for mercado in todos_mercados:
            for producto in todos_productos:
                pm = PrecioMercado.query.filter_by(mercado_id=mercado.id, producto_id=producto.id).first()
                if not pm:
                    db.session.add(
                        PrecioMercado(
                            mercado_id=mercado.id,
                            producto_id=producto.id,
                            precio=round(random.uniform(800.0, 4500.0), 2),
                        )
                    )
                    precios_agregados += 1
        db.session.commit()
        if precios_agregados > 0:
            print(f"Se asignaron {precios_agregados} precios nuevos en los mercados.")

        if Usuario.query.filter_by(nombre_usuario='cliente1').count() == 0:
            print("Creando cliente de ejemplo...")
            contrasena_hasheada = generate_password_hash('12345', method='pbkdf2:sha256')
            usuario_cliente = Usuario(
                nombre_usuario='cliente1',
                correo='cliente1@prueba.com',
                contrasena=contrasena_hasheada,
                rol='cliente',
                esta_verificado=True,
            )
            db.session.add(usuario_cliente)
            db.session.commit()
            print("Cliente de ejemplo creado (usuario: cliente1@prueba.com / 12345)")


if __name__ == '__main__':
    sembrar_datos()
    print("Carga inicial completa.")
