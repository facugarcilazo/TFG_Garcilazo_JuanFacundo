from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario, Mercado

autenticacion_bp = Blueprint('autenticacion', __name__)


@autenticacion_bp.route('/iniciar_sesion', methods=['GET', 'POST'])
def iniciar_sesion():
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        correo = request.form.get('correo')
        contrasena = request.form.get('contrasena')

        usuario = Usuario.query.filter_by(correo=correo).first()

        if usuario and check_password_hash(usuario.contrasena, contrasena):
            if not usuario.esta_verificado:
                flash('Por favor, verifica tu correo electrónico antes de iniciar sesión. (Si estás probando, busca el enlace en la consola de ejecución)', 'error')
                return redirect(url_for('autenticacion.iniciar_sesion'))

            recordar = True if request.form.get('recordar') else False
            login_user(usuario, remember=recordar)
            flash('Sesión iniciada correctamente', 'success')
            if usuario.rol == 'mercado':
                return redirect(url_for('panel_mercado'))
            return redirect(url_for('cliente_inicio'))

        flash('Correo electrónico o contraseña incorrectos', 'error')

    return render_template('iniciar_sesion.html')


@autenticacion_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('inicio'))

    # 'tipo' podría ser 'mercado' o 'cliente'
    tipo_registro = request.args.get('tipo', 'cliente')

    if request.method == 'POST':
        nombre_usuario = request.form.get('nombre_usuario')
        correo = request.form.get('correo')
        contrasena = request.form.get('contrasena')
        rol = request.form.get('rol', 'cliente')

        # Comprobar si el usuario ya existe
        usuario_existe = Usuario.query.filter(
            (Usuario.correo == correo) | (Usuario.nombre_usuario == nombre_usuario)
        ).first()
        if usuario_existe:
            flash('El correo electrónico o nombre de usuario ya está registrado.', 'error')
            return redirect(url_for('autenticacion.registro', tipo=tipo_registro))

        # Crear nuevo usuario con contraseña encriptada
        contrasena_hasheada = generate_password_hash(contrasena, method='pbkdf2:sha256')
        nuevo_usuario = Usuario(
            nombre_usuario=nombre_usuario,
            correo=correo,
            contrasena=contrasena_hasheada,
            rol=rol
        )

        db.session.add(nuevo_usuario)
        db.session.commit()

        # Si es mercado, también crear el perfil del comercio
        if rol == 'mercado':
            nombre_mercado = request.form.get('nombre_mercado')
            direccion = request.form.get('direccion')
            nuevo_mercado = Mercado(nombre=nombre_mercado, direccion=direccion, dueno=nuevo_usuario)
            db.session.add(nuevo_mercado)
            db.session.commit()

        # Generar token temporal de verificación
        from itsdangerous import URLSafeTimedSerializer
        from flask_mail import Message
        import sys

        serializador = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        token = serializador.dumps(correo, salt='confirmar-correo')
        enlace = url_for('autenticacion.verificar_correo', token=token, _external=True)

        # Enviar correo (o simularlo en consola si MAIL_SUPPRESS_SEND=True)
        mensaje = Message(
            'Verifica tu cuenta en Maipú Ahorra',
            sender='noreply@maipuahorra.com',
            recipients=[correo]
        )
        mensaje.body = (
            f'¡Hola {nombre_usuario}!\n\n'
            f'Por favor, verifica tu cuenta haciendo clic en el siguiente enlace:\n{enlace}\n\n'
            f'Si no creaste esta cuenta, ignora este correo.'
        )

        try:
            from app import correo_instancia
            correo_instancia.send(mensaje)
            print(f"\n[SISTEMA DE CORREO SIMULADO] Correo enviado a {correo}:\n{mensaje.body}\n", file=sys.stderr)
        except Exception as error:
            print(f"Error simulando envío: {error}", file=sys.stderr)

        if current_app.config.get('MAIL_SUPPRESS_SEND', False):
            flash(
                f'¡Registro exitoso! Enlace de verificación generado: '
                f'<a href="{enlace}" style="color: #00f3ff; text-decoration: underline; font-weight: bold; margin-left: 0.5rem;">'
                f'[Activar Cuenta Ahora]</a>',
                'success'
            )
        else:
            flash('Registro exitoso. Te hemos enviado un enlace de verificación a tu correo.', 'success')
        return redirect(url_for('autenticacion.iniciar_sesion'))

    return render_template('registro.html', tipo_registro=tipo_registro)


@autenticacion_bp.route('/verificar/<token>')
def verificar_correo(token):
    from itsdangerous import URLSafeTimedSerializer, SignatureExpired

    serializador = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        # El token dura 1 hora (3600 segundos)
        correo = serializador.loads(token, salt='confirmar-correo', max_age=3600)
    except SignatureExpired:
        flash('El enlace de verificación ha expirado.', 'error')
        return redirect(url_for('autenticacion.iniciar_sesion'))
    except Exception:
        flash('El enlace de verificación es inválido.', 'error')
        return redirect(url_for('autenticacion.iniciar_sesion'))

    usuario = Usuario.query.filter_by(correo=correo).first()
    if not usuario:
        flash('No se encontró el usuario asociado a este enlace.', 'error')
        return redirect(url_for('autenticacion.registro'))

    if usuario.esta_verificado:
        flash('La cuenta ya estaba verificada. Inicia sesión.', 'success')
    else:
        usuario.esta_verificado = True
        db.session.commit()
        flash('¡Cuenta verificada exitosamente! Ahora puedes iniciar sesión.', 'success')

    return redirect(url_for('autenticacion.iniciar_sesion'))


@autenticacion_bp.route('/cerrar_sesion')
@login_required
def cerrar_sesion():
    logout_user()
    flash('Sesión cerrada exitosamente.', 'success')
    return redirect(url_for('inicio'))


@autenticacion_bp.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    if request.method == 'POST':
        nombre_usuario = request.form.get('nombre_usuario')
        correo = request.form.get('correo')
        contrasena = request.form.get('contrasena')

        # Verificar que el nombre de usuario o correo no exista en otro usuario
        usuario_existente = Usuario.query.filter(
            ((Usuario.correo == correo) | (Usuario.nombre_usuario == nombre_usuario))
            & (Usuario.id != current_user.id)
        ).first()

        if usuario_existente:
            if usuario_existente.correo == correo:
                flash('Ese correo electrónico ya está en uso por otra cuenta.', 'error')
            else:
                flash('Ese nombre de usuario ya está en uso.', 'error')
            return redirect(url_for('autenticacion.perfil'))

        current_user.nombre_usuario = nombre_usuario
        current_user.correo = correo

        # Si se completó el campo contraseña, actualizarla
        if contrasena and contrasena.strip():
            current_user.contrasena = generate_password_hash(contrasena, method='pbkdf2:sha256')

        db.session.commit()
        flash('Perfil actualizado con éxito.', 'success')

        # Redirigir al panel correspondiente
        if current_user.rol == 'mercado':
            return redirect(url_for('panel_mercado'))
        return redirect(url_for('cliente_inicio'))

    return render_template('perfil.html')
