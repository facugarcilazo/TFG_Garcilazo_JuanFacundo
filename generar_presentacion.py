import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Paleta de colores Maipú Ahorra (Dark Neon Glassmorphism)
    BG_COLOR = RGBColor(11, 15, 23)         # #0b0f17 Azul petróleo muy oscuro
    CARD_BG = RGBColor(21, 28, 41)          # #151c29 Tarjeta oscura
    CARD_BORDER = RGBColor(0, 180, 216)     # Borde cian sutil
    TEXT_WHITE = RGBColor(255, 255, 255)    # #ffffff
    TEXT_MUTED = RGBColor(165, 177, 194)    # #a5b1c2
    CYAN_NEON = RGBColor(0, 243, 255)       # #00f3ff
    PINK_NEON = RGBColor(255, 42, 75)       # #ff2a4b
    GREEN_ACCENT = RGBColor(0, 255, 136)    # #00ff88

    def apply_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category_text="SEMINARIO FINAL DE INFORMÁTICA - TRABAJO FINAL DE GRADO"):
        # Categoría superior
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = CYAN_NEON

        # Título principal
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.75))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.size = Pt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_WHITE

        # Línea separadora decorativa
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = RGBColor(30, 41, 59)
        line.line.fill.background()

    def create_card(slide, left, top, width, height, title, items, badge="", badge_color=CYAN_NEON):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.2)

        tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.2), width - Inches(0.4), height - Inches(0.4))
        tf = tb.text_frame
        tf.word_wrap = True

        if badge:
            p_badge = tf.paragraphs[0]
            p_badge.text = badge.upper()
            p_badge.font.size = Pt(9)
            p_badge.font.bold = True
            p_badge.font.color.rgb = badge_color
            p_badge.space_after = Pt(4)
            p_title = tf.add_paragraph()
        else:
            p_title = tf.paragraphs[0]

        p_title.text = title
        p_title.font.size = Pt(16)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_WHITE
        p_title.space_after = Pt(10)

        for it in items:
            p = tf.add_paragraph()
            p.text = "• " + it
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_MUTED
            p.space_after = Pt(6)

    # ==========================================================
    # SLIDE 1: PORTADA
    # ==========================================================
    s1 = prs.slides.add_slide(blank_layout)
    apply_bg(s1)

    # Glow decorativo central
    glow = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.2), Inches(10.9), Inches(5.1))
    glow.fill.solid()
    glow.fill.fore_color.rgb = CARD_BG
    glow.line.color.rgb = CYAN_NEON
    glow.line.width = Pt(2)

    tb1 = s1.shapes.add_textbox(Inches(1.8), Inches(1.7), Inches(9.7), Inches(4.1))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p0 = tf1.paragraphs[0]
    p0.text = "DEFENSA ORAL DE TRABAJO FINAL DE GRADO"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = CYAN_NEON
    p0.space_after = Pt(8)

    p1 = tf1.add_paragraph()
    p1.text = "MAIPÚ AHORRA"
    p1.font.size = Pt(42)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_WHITE

    p2 = tf1.add_paragraph()
    p2.text = "Plataforma Web Inteligente de Comparación de Precios, Fomento del Comercio Local y Business Intelligence"
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_MUTED
    p2.space_after = Pt(28)

    p3 = tf1.add_paragraph()
    p3.text = "Tesista: Juan Facundo Garcilazo  |  Materia: Seminario Final de Informática"
    p3.font.size = Pt(13)
    p3.font.bold = True
    p3.font.color.rgb = TEXT_WHITE
    p3.space_after = Pt(4)

    p4 = tf1.add_paragraph()
    p4.text = "Evaluador / Tutor: Prof. Marisa  •  Prototipo Operativo 100% Verificado"
    p4.font.size = Pt(12)
    p4.font.color.rgb = GREEN_ACCENT

    # ==========================================================
    # SLIDE 2: PLANTEAMIENTO DEL PROBLEMA
    # ==========================================================
    s2 = prs.slides.add_slide(blank_layout)
    apply_bg(s2)
    add_header(s2, "Planteamiento del Problema y Contexto Local")

    create_card(s2, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Dispersión de Precios",
                ["Variación de más del 35% en artículos idénticos de la canasta básica.",
                 "Inflación y falta de precios de referencia claros en Maipú.",
                 "Dificultad de los vecinos para saber dónde conviene comprar su canasta total."],
                "SITUACIÓN ACTUAL", PINK_NEON)

    create_card(s2, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Asimetría de Información",
                ["Pérdida de tiempo y gasto de combustible visitando comercios.",
                 "Promociones dispersas en redes sociales o pizarras físicas no centralizadas.",
                 "El comprador termina comprando a ciegas por proximidad."],
                "IMPACTO AL COMPRADOR", CYAN_NEON)

    create_card(s2, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Desventaja de Comercios",
                ["Pymes y mercados de barrio sin herramientas accesibles de Business Intelligence.",
                 "Incapacidad de medir la demanda no satisfecha y pérdida de clientes frente a grandes cadenas.",
                 "Falta de fidelización con cupones validados en punto de venta."],
                "IMPACTO AL COMERCIO", GREEN_ACCENT)

    # ==========================================================
    # SLIDE 3: OBJETIVOS DEL PROYECTO
    # ==========================================================
    s3 = prs.slides.add_slide(blank_layout)
    apply_bg(s3)
    add_header(s3, "Objetivos del Proyecto")

    # Objetivo General
    card_gen = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.733), Inches(1.6))
    card_gen.fill.solid()
    card_gen.fill.fore_color.rgb = CARD_BG
    card_gen.line.color.rgb = CYAN_NEON
    card_gen.line.width = Pt(1.5)

    tf_gen = card_gen.text_frame
    tf_gen.word_wrap = True
    pg0 = tf_gen.paragraphs[0]
    pg0.text = "OBJETIVO GENERAL"
    pg0.font.size = Pt(11)
    pg0.font.bold = True
    pg0.font.color.rgb = CYAN_NEON
    pg0.space_after = Pt(4)
    pg1 = tf_gen.add_paragraph()
    pg1.text = "Desarrollar e implementar un sistema web full-stack, intuitivo y seguro, que optimice la toma de decisiones de compra en Maipú mediante la comparación automatizada de canastas de consumo, premiando el ahorro con cupones QR y dotando a los comercios de herramientas de BI para su gestión competitiva."
    pg1.font.size = Pt(14)
    pg1.font.color.rgb = TEXT_WHITE

    # 3 Objetivos Específicos
    create_card(s3, Inches(0.8), Inches(3.7), Inches(3.6), Inches(3.1),
                "Comparador Inteligente",
                ["Algoritmo que calcula el costo total por comercio.",
                 "Detección del supermercado más económico.",
                 "Cálculo automático de ahorro en pesos y tiempo."],
                "OBJETIVO ESPECÍFICO 1", CYAN_NEON)

    create_card(s3, Inches(4.8), Inches(3.7), Inches(3.6), Inches(3.1),
                "Validación QR en Caja",
                ["Generación de cupón único alfanumérico.",
                 "Escáner QR nativo por cámara web (WebRTC).",
                 "Verificación transaccional anti-reuso."],
                "OBJETIVO ESPECÍFICO 2", GREEN_ACCENT)

    create_card(s3, Inches(8.8), Inches(3.7), Inches(3.6), Inches(3.1),
                "BI y Compromiso Social",
                ["Métricas comerciales: listas ganadas, clientes nuevos, ingresos.",
                 "Gestión integral de catálogo, precios y stock.",
                 "Micro-donaciones comunitarias integradas."],
                "OBJETIVO ESPECÍFICO 3", PINK_NEON)

    # ==========================================================
    # SLIDE 4: ARQUITECTURA DEL SISTEMA
    # ==========================================================
    s4 = prs.slides.add_slide(blank_layout)
    apply_bg(s4)
    add_header(s4, "Arquitectura del Sistema (Patrón MVC + Cloud)")

    create_card(s4, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Capa de Presentación (Vista)",
                ["HTML5 Semántico + Jinja2 Templates.",
                 "Estética Glassmorphism Neón en Vanilla CSS3.",
                 "Vanilla JavaScript para reactividad ligera en cliente.",
                 "Html5-Qrcode: API WebRTC para acceso directo a cámara del dispositivo.",
                 "Diseño responsive adaptable a móviles y PC de escritorio."],
                "FRONT-END (CLIENTE)", CYAN_NEON)

    create_card(s4, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Capa de Negocio (Controlador)",
                ["Framework Python Flask 3.0.2.",
                 "Arquitectura modular desacoplada mediante Blueprints (auth y core).",
                 "Mapeo Objeto-Relacional con Flask-SQLAlchemy 3.1.",
                 "Autenticación y sesiones seguras con Flask-Login.",
                 "Gestión de tokens criptográficos con ItsDangerous."],
                "BACK-END (SERVIDOR)", GREEN_ACCENT)

    create_card(s4, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "Persistencia Híbrida (Modelo)",
                ["SQLite 3 local (instance/market.db): Autonomía, velocidad y transaccionalidad ACID local sin caída de red.",
                 "Firebase Realtime Database: Sincronización en la nube vía REST API para respaldo multiplataforma.",
                 "Mecanismo tolerante a fallos: La app funciona 100% offline si no hay internet."],
                "BASE DE DATOS (HÍBRIDA)", PINK_NEON)

    # ==========================================================
    # SLIDE 5: STACK TECNOLÓGICO Y JUSTIFICACIONES
    # ==========================================================
    s5 = prs.slides.add_slide(blank_layout)
    apply_bg(s5)
    add_header(s5, "Stack Tecnológico y Justificación Técnica")

    rows = [
        ("Python 3 & Flask 3.0", "Lenguaje y Framework Web", "Simplicidad, modularidad por Blueprints, bajo consumo de memoria y máxima velocidad de procesamiento."),
        ("SQLAlchemy 3.1 & SQLite", "ORM y Persistencia Relacional", "Garantía transaccional ACID, prevención nativa de SQL Injection y portabilidad 100% autónoma."),
        ("Firebase Realtime DB", "Cloud Persistence & Backup", "Respaldo automático en la nube en tiempo real, facilitando disponibilidad de datos multiplataforma."),
        ("Html5-Qrcode (WebRTC)", "Lector de Códigos QR", "Permite escanear con la cámara sin forzar al usuario a descargar aplicaciones móviles pesadas."),
        ("Vanilla CSS Neón / Glass", "Estilo Visual & UI", "Cero dependencias externas (sin node_modules frágiles), carga ultra rápida e identidad visual atractiva."),
        ("PBKDF2:SHA256 & ItsDangerous", "Criptografía y Tokens", "Hashing seguro con salt único y tokens con expiración temporal para verificación de cuentas.")
    ]

    top_pos = 1.8
    for comp, role, just in rows:
        row_box = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(top_pos), Inches(11.733), Inches(0.72))
        row_box.fill.solid()
        row_box.fill.fore_color.rgb = CARD_BG
        row_box.line.color.rgb = RGBColor(30, 41, 59)
        row_box.line.width = Pt(1)

        tb = row_box.text_frame
        tb.word_wrap = True
        p = tb.paragraphs[0]
        p.text = f"{comp}  |  {role}"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = CYAN_NEON

        p2 = tb.add_paragraph()
        p2.text = just
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_MUTED

        top_pos += 0.85

    # ==========================================================
    # SLIDE 6: MODELO DE DATOS RELACIONAL
    # ==========================================================
    s6 = prs.slides.add_slide(blank_layout)
    apply_bg(s6)
    add_header(s6, "Modelo de Datos Relacional (Entidades)")

    create_card(s6, Inches(0.8), Inches(1.8), Inches(3.6), Inches(2.4),
                "User (Usuarios)",
                ["id (PK), username, email, password (hash), role ('client' / 'market'), is_verified (bool).",
                 "Control de identidad y rol centralizado."],
                "AUTENTICACIÓN", CYAN_NEON)

    create_card(s6, Inches(4.8), Inches(1.8), Inches(3.6), Inches(2.4),
                "Market & Product",
                ["Market: id, name, address, user_id (FK).",
                 "Product: id, name, category, image_url.",
                 "Catálogo global estandarizado."],
                "CATÁLOGO BASE", GREEN_ACCENT)

    create_card(s6, Inches(8.8), Inches(1.8), Inches(3.6), Inches(2.4),
                "MarketPrice (Precios y Stock)",
                ["market_id (FK), product_id (FK), price, stock, last_updated.",
                 "Relación M:N que independiza precios y stock por local."],
                "TABLA VINCULAR M:N", PINK_NEON)

    create_card(s6, Inches(0.8), Inches(4.5), Inches(5.6), Inches(2.3),
                "ShoppingList & ShoppingListItem",
                ["ShoppingList: user_id (FK), name, created_at.",
                 "ShoppingListItem: list_id (FK), product_id (FK), quantity.",
                 "Estructura dinámica de canasta activa antes de confirmación."],
                "COMPRAS DEL CLIENTE", CYAN_NEON)

    create_card(s6, Inches(6.8), Inches(4.5), Inches(5.733), Inches(2.3),
                "DiscountCode (Transaccional)",
                ["code (UNIQUE, 'NEON-XXXXXX'), user_id, list_id, market_id.",
                 "used (bool, control anti-reuso), discount_percentage (10%).",
                 "savings_amount, donation_amount, total_amount.",
                 "Registro inmutable del canje y cálculo de BI."],
                "CUPÓN Y AUDITORÍA", GREEN_ACCENT)

    # ==========================================================
    # SLIDE 7: NIVELES DE SEGURIDAD IMPLEMENTADOS (CLAVE CAE)
    # ==========================================================
    s7 = prs.slides.add_slide(blank_layout)
    apply_bg(s7)
    add_header(s7, "Niveles de Seguridad Implementados (OWASP / CAE)")

    sec_items = [
        ("Criptografía de Contraseñas", "PBKDF2:SHA256 con salt dinámico aleatorio. Protección contra ataques de fuerza bruta y tablas arcoíris.", "NIVEL 1: CREDENCIALES", CYAN_NEON),
        ("Tokens Temporales Firmados", "ItsDangerous (URLSafeTimedSerializer con HMAC). Expiración a los 3600s para activación de cuentas por correo.", "NIVEL 2: VERIFICACIÓN", GREEN_ACCENT),
        ("Control de Acceso (RBAC)", "Validación estricta de roles ('client' / 'market') en cada ruta protegida con @login_required.", "NIVEL 3: AUTORIZACIÓN", CYAN_NEON),
        ("Aislamiento Multi-inquilino", "Verificación de propiedad obligatoria: ningún comercio puede ver o editar productos de otro local.", "NIVEL 4: PRIVACIDAD", PINK_NEON),
        ("Prevención de Inyección SQL", "Uso exclusivo del ORM SQLAlchemy. Consultas parametrizadas que neutralizan sentencias SQL maliciosas.", "NIVEL 5: BASE DE DATOS", GREEN_ACCENT),
        ("Sanitización y Anti-Replay", "Werkzeug secure_filename() contra Path Traversal + Cupones QR de un solo uso mediante flag used atómico.", "NIVEL 6: TRANSACCIONES", PINK_NEON),
    ]

    pos_x = [0.8, 4.8, 8.8]
    pos_y = [1.8, 4.5]

    for idx, (title, desc, badge, color) in enumerate(sec_items):
        px = Inches(pos_x[idx % 3])
        py = Inches(pos_y[idx // 3])
        create_card(s7, px, py, Inches(3.6), Inches(2.4), title, [desc], badge, color)

    # ==========================================================
    # SLIDE 8: LÓGICA DE NEGOCIO: COMPARADOR
    # ==========================================================
    s8 = prs.slides.add_slide(blank_layout)
    apply_bg(s8)
    add_header(s8, "Lógica de Negocio: Algoritmo Comparador Inteligente")

    create_card(s8, Inches(0.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "1. Selección de Canasta",
                ["El comprador navega el catálogo con 22 productos de la canasta básica.",
                 "Filtros en tiempo real por categoría (Lácteos, Carnicería, Despensa, etc.).",
                 "Añade ítems y ajusta cantidades en su lista de compras activa."],
                "PASO 1", CYAN_NEON)

    create_card(s8, Inches(4.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "2. Cálculo Multiproducto",
                ["El algoritmo itera sobre todos los mercados registrados.",
                 "Verifica que el comercio disponga de todos los artículos de la lista.",
                 "Calcula: Total = Σ (Precio_i × Cantidad_i).",
                 "Ordena los comercios y destaca al más económico.",
                 "Calcula el ahorro neto respecto al competidor más caro."],
                "PASO 2", GREEN_ACCENT)

    create_card(s8, Inches(8.8), Inches(1.8), Inches(3.6), Inches(5.0),
                "3. Emisión de Cupón Único",
                ["Genera un código alfanumérico irrepetible con prefijo 'NEON-'.",
                 "Crea dinámicamente el código QR para presentar en caja.",
                 "Brinda opción de micro-donación del ahorro obtenido a comedores locales."],
                "PASO 3", PINK_NEON)

    # ==========================================================
    # SLIDE 9: LECTOR QR WEBRTC EN CAJA
    # ==========================================================
    s9 = prs.slides.add_slide(blank_layout)
    apply_bg(s9)
    add_header(s9, "Innovación en Punto de Venta: Validación QR por Cámara")

    create_card(s9, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0),
                "Tecnología y Flujo de Escaneo",
                ["Integración de Html5-Qrcode ejecutada en el navegador del comerciante.",
                 "Invocación de la API WebRTC nativa (navigator.mediaDevices.getUserMedia).",
                 "3 Modos de Validación Disponibles:",
                 "  a) Cámara en vivo desde celular o notebook.",
                 "  b) Carga de imagen o captura de pantalla del QR.",
                 "  c) Ingreso manual del código alfanumérico."],
                "TECNOLOGÍA WEBRTC", CYAN_NEON)

    create_card(s9, Inches(6.8), Inches(1.8), Inches(5.733), Inches(5.0),
                "Optimización para Cobro en Caja",
                ["Detalle del pedido sin imágenes (diseñado para máxima agilidad visual del cajero).",
                 "Desglose financiero claro: Subtotal, Descuento del 10%, Total a Cobrar y Donación.",
                 "Botón '✓ Aceptar y Canjear Pedido': Marca el código como utilizado.",
                 "Protección Anti-Replay: Si se escanea de nuevo, avisa '❌ CÓDIGO YA UTILIZADO'.",
                 "Botón para imprimir comprobante físico si se requiere."],
                "OPERACIÓN EN CAJA", GREEN_ACCENT)

    # ==========================================================
    # SLIDE 10: DEMO EN VIVO
    # ==========================================================
    s10 = prs.slides.add_slide(blank_layout)
    apply_bg(s10)

    demo_card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.2), Inches(10.9), Inches(5.1))
    demo_card.fill.solid()
    demo_card.fill.fore_color.rgb = CARD_BG
    demo_card.line.color.rgb = GREEN_ACCENT
    demo_card.line.width = Pt(2.5)

    tf_demo = demo_card.text_frame
    tf_demo.word_wrap = True

    pd0 = tf_demo.paragraphs[0]
    pd0.text = "DEMOSTRACIÓN EN TIEMPO REAL"
    pd0.font.size = Pt(14)
    pd0.font.bold = True
    pd0.font.color.rgb = GREEN_ACCENT
    pd0.space_after = Pt(10)

    pd1 = tf_demo.add_paragraph()
    pd1.text = "PROTOTIPO OPERATIVO AL 100%"
    pd1.font.size = Pt(36)
    pd1.font.bold = True
    pd1.font.color.rgb = TEXT_WHITE
    pd1.space_after = Pt(24)

    steps = [
        "1. Flujo del Comprador: Armado de canasta, comparación en vivo, generación de cupón y QR.",
        "2. Flujo del Comerciante: Escaneo por cámara, verificación del pedido y canje en caja.",
        "3. Panel de Business Intelligence: Actualización inmediata de métricas y edición de stock/precios.",
        "4. Evidencia de Seguridad: Verificación de cuentas por correo con token criptográfico."
    ]
    for st in steps:
        p = tf_demo.add_paragraph()
        p.text = "▶  " + st
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_MUTED
        p.space_after = Pt(8)

    # ==========================================================
    # SLIDE 11: BI & IMPACTO SOCIAL
    # ==========================================================
    s11 = prs.slides.add_slide(blank_layout)
    apply_bg(s11)
    add_header(s11, "Métricas de Negocio (BI) e Impacto Social")

    create_card(s11, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0),
                "Business Intelligence para Comercios",
                ["Listas de Compras Ganadas (Mes y Total): Evalúa la efectividad de sus precios.",
                 "Clientes Nuevos Atraídos: Mide la adquisición de nuevos consumidores que eligieron el local.",
                 "Ingresos Potenciales Proyectados: Estimación económica de ventas impulsadas por la plataforma.",
                 "Gestión Ágil: Modal interactivo para actualizar Precio y Stock de forma inmediata."],
                "EMPODERAMIENTO PYME", CYAN_NEON)

    create_card(s11, Inches(6.8), Inches(1.8), Inches(5.733), Inches(5.0),
                "Impacto Social y Sostenibilidad",
                ["Economía Familiar: Ahorros comprobados del 10% al 35% en compras mensuales.",
                 "Métricas Ambientales: Cálculo de kilómetros y tiempo no recorridos gracias a la compra planificada.",
                 "Solidaridad Integrada: Los vecinos pueden donar el dinero ahorrado a comedores locales.",
                 "Círculo Virtuoso: El dinero queda en el comercio del barrio y ayuda a la comunidad."],
                "COMUNIDAD Y SOLIDARIDAD", PINK_NEON)

    # ==========================================================
    # SLIDE 12: CONCLUSIONES Y TRABAJOS FUTUROS
    # ==========================================================
    s12 = prs.slides.add_slide(blank_layout)
    apply_bg(s12)
    add_header(s12, "Conclusiones y Trabajos Futuros")

    create_card(s12, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0),
                "Conclusiones del Trabajo",
                ["Se cumplieron al 100% los objetivos planteados para el Seminario Final.",
                 "Prototipo plenamente operativo, testeado y resiliente a fallos de conectividad.",
                 "Se implementaron estándares rigurosos de seguridad defensiva (OWASP).",
                 "Arquitectura desacoplada y escalable basada en Flask y persistencia híbrida.",
                 "Aporte concreto de valor tecnológico y social a la comunidad de Maipú."],
                "LOGROS ACADÉMICOS", GREEN_ACCENT)

    create_card(s12, Inches(6.8), Inches(1.8), Inches(5.733), Inches(5.0),
                "Líneas de Desarrollo Futuras",
                ["Integración de pasarela de pagos digitales (Mercado Pago / Transferencias 3.0).",
                 "Conversión a Progressive Web App (PWA) instalable en Android e iOS con notificaciones push.",
                 "Geolocalización en mapa interactivo mostrando radio de cercanía y rutas óptimas.",
                 "Modelos de Machine Learning predictivos de evolución de precios estacionales."],
                "ESCALABILIDAD Y FUTURO", CYAN_NEON)

    # ==========================================================
    # SLIDE 13: CIERRE
    # ==========================================================
    s13 = prs.slides.add_slide(blank_layout)
    apply_bg(s13)

    close_card = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.2), Inches(10.9), Inches(5.1))
    close_card.fill.solid()
    close_card.fill.fore_color.rgb = CARD_BG
    close_card.line.color.rgb = CYAN_NEON
    close_card.line.width = Pt(2)

    tf_close = close_card.text_frame
    tf_close.word_wrap = True

    pc0 = tf_close.paragraphs[0]
    pc0.text = "TRABAJO FINAL DE GRADO - SEMINARIO DE INFORMÁTICA"
    pc0.font.size = Pt(13)
    pc0.font.bold = True
    pc0.font.color.rgb = CYAN_NEON
    pc0.space_after = Pt(12)

    pc1 = tf_close.add_paragraph()
    pc1.text = "¡Muchas Gracias por su Atención!"
    pc1.font.size = Pt(38)
    pc1.font.bold = True
    pc1.font.color.rgb = TEXT_WHITE
    pc1.space_after = Pt(20)

    pc2 = tf_close.add_paragraph()
    pc2.text = "Tesista: Juan Facundo Garcilazo  •  Proyecto: Maipú Ahorra"
    pc2.font.size = Pt(15)
    pc2.font.color.rgb = TEXT_WHITE
    pc2.space_after = Pt(8)

    pc3 = tf_close.add_paragraph()
    pc3.text = "Repositorio: https://github.com/facugarcilazo/TFG_Garcilazo_JuanFacundo.git"
    pc3.font.size = Pt(13)
    pc3.font.color.rgb = CYAN_NEON
    pc3.space_after = Pt(24)

    pc4 = tf_close.add_paragraph()
    pc4.text = "Quedo a total disposición del Tribunal Evaluador para la ronda de preguntas."
    pc4.font.size = Pt(14)
    pc4.font.bold = True
    pc4.font.color.rgb = GREEN_ACCENT

    # ==========================================================
    # SLIDE 14: BACKUP A - SINCRONIZACIÓN FIREBASE
    # ==========================================================
    s14 = prs.slides.add_slide(blank_layout)
    apply_bg(s14)
    add_header(s14, "Anexo / Backup A: Arquitectura de Persistencia y Sync Cloud", "DIAPOSITIVA DE RESPALDO")

    create_card(s14, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0),
                "Mecanismo de Sincronización",
                ["SQLite atiende las transacciones locales del servidor de forma atómica (ACID).",
                 "El hook @app.after_request detecta peticiones que modifican estado (POST/PUT/DELETE).",
                 "Exporta el estado completo relacional a un payload JSON estructurado.",
                 "Envía un HTTP PUT a Firebase Realtime Database bajo el nodo /maipu_ahorra_db.",
                 "Al iniciar la app, ejecuta pull_from_firebase() para restaurar datos si SQLite estaba vacío."],
                "SINCRONIZACIÓN ASÍNCRONA", CYAN_NEON)

    create_card(s14, Inches(6.8), Inches(1.8), Inches(5.733), Inches(5.0),
                "Tolerancia a Fallos Offline",
                ["Si no hay conexión a internet (errno 11001 / timeout), el bloque try-catch aísla la falla.",
                 "La aplicación no detiene su ejecución ni muestra errores al usuario final.",
                 "Las ventas en caja y los registros continúan funcionando localmente en SQLite.",
                 "Garantiza que la defensa oral nunca falle por cortes de red en el aula."],
                "RESILIENCIA OPERATIVA", GREEN_ACCENT)

    # ==========================================================
    # SLIDE 15: BACKUP B - CÓDIGO CRIPTOGRÁFICO
    # ==========================================================
    s15 = prs.slides.add_slide(blank_layout)
    apply_bg(s15)
    add_header(s15, "Anexo / Backup B: Evidencias de Código en Seguridad", "DIAPOSITIVA DE RESPALDO")

    create_card(s15, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0),
                "Tokens de Verificación (ItsDangerous)",
                ["s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])",
                 "token = s.dumps(email, salt='email-confirm')",
                 "Validación: s.loads(token, salt='email-confirm', max_age=3600)",
                 "Manejo de excepciones: SignatureExpired e InvalidToken.",
                 "Garantiza que solo el legítimo propietario del correo active la cuenta."],
                "IMPLEMENTACIÓN EN AUTH.PY", GREEN_ACCENT)

    create_card(s15, Inches(6.8), Inches(1.8), Inches(5.733), Inches(5.0),
                "Control de Propiedad y Anti-Replay",
                ["Aislamiento Multi-inquilino:",
                 "  if mp.market_id != market.id: flash('No autorizado')",
                 "Anti-Replay en Canje QR:",
                 "  if code.used: flash('Código ya utilizado')",
                 "  else: code.used = True; db.session.commit()",
                 "Sanitización de Subidas: secure_filename(image_file.filename)."],
                "IMPLEMENTACIÓN EN APP.PY", PINK_NEON)

    output_path = os.path.abspath("Defensa_Tesis_Maipu_Ahorra.pptx")
    prs.save(output_path)
    print(f"Presentación generada exitosamente en: {output_path}")

if __name__ == '__main__':
    create_deck()
