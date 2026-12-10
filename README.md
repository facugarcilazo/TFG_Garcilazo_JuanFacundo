Trabajo Final de Grado - Garcilazo Juan Facundo
# Maipú Ahorra

&emsp; **Repositorio Oficial:** [https://github.com/facugarcilazo/TFG_Garcilazo_JuanFacundo.git](https://github.com/facugarcilazo/TFG_Garcilazo_JuanFacundo.git)  
&emsp; **Video Demostrativo:** [https://www.youtube.com/watch?v=wmZK1Ug1CCg](https://www.youtube.com/watch?v=wmZK1Ug1CCg)

---

## 1. Descripción del Proyecto

**Maipú Ahorra** es una plataforma web inteligente de comparación de precios y fomento del comercio local diseñada con estética Neón Dark/Glassmorphism para el Seminario Final de Informática. La plataforma permite a los consumidores comparar en tiempo real canastas completas de productos entre supermercados locales para identificar la opción más económica, generar un cupón de descuento con código QR único, registrar métricas de ahorro/tiempo y realizar micro-donaciones a comedores comunitarios. A su vez, los comercios disponen de un panel de gestión con métricas de Business Intelligence (BI), control de inventario/precios y un sistema de escaneo QR por cámara para validar y canjear ventas en caja.

---

## 2. Tecnologías Utilizadas

| Capa | Componente / Librería | Versión | Justificación Técnica |
| :--- | :--- | :--- | :--- |
| **Lenguaje** | **Python** | 3.10+ / 3.13 | Lenguaje multiparadigma, tipado dinámico, seguro y de alta legibilidad para lógica de backend. |
| **Framework Web** | **Flask** | 3.0.2 | Microframework WSGI ligero y modular. Implementa arquitectura por Blueprints para desacoplar autenticación y lógica de negocio. |
| **Seguridad / Sesiones** | **Flask-Login** | 0.6.3 | Manejo seguro de sesiones HTTP mediante cookies firmadas, protección contra fijación de sesión y decorador `@login_required`. |
| **Criptografía** | **Werkzeug Security** | 3.0.1 | Hashing unidireccional de contraseñas mediante algoritmo PBKDF2:SHA256 con salt aleatorio independiente por usuario. |
| **Tokens Temporales** | **ItsDangerous** | 2.2.0 | Serialización criptográfica basada en HMAC-SHA1 para generación de tokens de verificación de cuenta por correo con expiración programada (1 hora). |
| **Base de Datos Local** | **SQLite** | 3+ | Base de datos relacional ligera, embebida y atómica (ACID), almacenada en `instance/market.db`. |
| **ORM** | **Flask-SQLAlchemy** | 3.1.1 | Mapeo objeto-relacional para abstracción de consultas SQL, prevención activa de inyección SQL (SQL Injection) y manejo de relaciones complejas. |
| **Persistencia Nube** | **Firebase Realtime Database** | REST API v1 | Sincronización cloud en tiempo real de todas las tablas relacionales para respaldo y disponibilidad multiplataforma. |
| **Notificaciones** | **Flask-Mail** | 0.9.1 | Sistema de envío de correos electrónicos transaccionales para validación de cuentas con soporte de modo simulado para entornos de prueba. |
| **Frontend UI/UX** | **HTML5 + CSS3 Puro** | Vanilla | Interfaz moderna con estética Neón y Glassmorphism (`backdrop-filter`), sin dependencia de frameworks pesados (React/Angular), optimizando el tiempo de carga. |
| **Lector QR** | **Html5-Qrcode** | 2.3.8 | API JavaScript para acceso a cámara mediante WebRTC (`getUserMedia`), permitiendo lectura de códigos QR en tiempo real desde celular o PC. |

---

## 3. Niveles de Seguridad Implementados

El prototipo incorpora múltiples capas de seguridad defensiva alineadas a las recomendaciones de OWASP:

1. **Protección de Credenciales (Anti-Rainbow Tables & Brute Force):**
   - Las contraseñas nunca se almacenan en texto plano. Se procesan mediante PBKDF2 (Password-Based Key Derivation Function 2) con función hash SHA-256 y salt criptográfico único por usuario (`generate_password_hash`).

2. **Control de Acceso Basado en Roles (RBAC - Role-Based Access Control):**
   - El sistema diferencia explícitamente entre roles `'cliente'` y `'mercado'`.
   - Cada ruta protegida valida no solo autenticación activa sino también pertenencia de rol (`if current_user.rol != 'mercado'`), impidiendo escalamiento de privilegios horizontal o vertical.

3. **Aislamiento Multi-Inquilino (Data Isolation & Ownership Verification):**
   - Los comerciantes solo pueden editar o actualizar precios de su propio local comercial (`if precio_mercado.mercado_id != mercado.id`).
   - Los clientes solo pueden manipular o eliminar ítems de su propia lista de compras activa (`if item.lista_compras.usuario_id == current_user.id`).

4. **Verificación Criptográfica de Identidad por Correo:**
   - La activación de cuentas utiliza tokens firmados digitalmente (`URLSafeTimedSerializer`). Los tokens expiran automáticamente tras 3600 segundos (1 hora) y previenen firmas apócrifas o manipuladas.

5. **Protección Transaccional de Cupones (Anti-Replay / Unicidad):**
   - Cada código generado (`CodigoDescuento`) posee un identificador alfanumérico único con prefijo `MaipuAhorra-`.
   - El sistema valida el estado booleano `utilizado`. Al ser canjeado en caja por el comerciante, se marca irreversiblemente como utilizado, impidiendo reutilización fraudulenta del descuento.

6. **Sanitización de Archivos Multimedia (Anti-Path Traversal):**
   - La carga de imágenes de nuevos productos pasa por `secure_filename()` de Werkzeug, evitando ataques de cruce de directorios (Path Traversal) hacia rutas del sistema operativo.

7. **Mitigación de Inyección SQL (SQLi Prevention):**
   - Todas las operaciones con la base de datos se ejecutan a través de consultas parametrizadas generadas por el ORM SQLAlchemy, neutralizando la inyección de sentencias SQL maliciosas.

---

## 4. Arquitectura del Sistema

El proyecto sigue una adaptación modular del patrón **Model-View-Controller (MVC)**:

```text
Proyecto Final Seminario Informatica/
├── models.py             # Capa de Modelos (Entidades Usuario, Mercado, Producto, PrecioMercado, CodigoDescuento, etc.)
├── app.py                # Controlador Principal (Rutas de negocio, cliente, tienda, pedidos y mercado)
├── auth.py               # Controlador de Autenticación (Blueprint /autenticacion: iniciar_sesion, registro, verificar_correo)
├── firebase_sync.py      # Módulo de sincronización y respaldo bidireccional en Firebase Cloud (/maipu_ahorra_bd)
├── seed.py               # Script de inicialización con 22 productos de la canasta básica e imágenes
├── requirements.txt      # Manifiesto de dependencias Python
├── instance/
│   └── market.db         # Base de datos local (SQLite)
├── static/
│   ├── styles.css        # Hoja de estilos con variables CSS (Tema Neón Glassmorphism)
│   ├── app.js            # Lógica interactiva cliente
│   └── imagenes/
│       ├── logo.png      # Identidad visual de Maipú Ahorra
│       └── productos/    # Catálogo de 22 imágenes de productos
└── templates/            # Capa de Vistas (Jinja2)
    ├── base.html         # Plantilla abstracta principal con alertas seguras
    ├── index.html        # Portada interactiva
    ├── iniciar_sesion.html
    ├── registro.html
    ├── perfil.html       # Edición de credenciales de usuario
    ├── cliente_inicio.html # Métricas de ahorro, km ahorrados y donaciones
    ├── cliente_tienda.html # Carrito inteligente y comparador en tiempo real
    ├── cliente_pedidos.html# Historial de compras del comprador
    ├── codigo_descuento.html # Visualización de cupón y QR generado
    ├── panel_mercado.html  # Dashboard BI, control de catálogo, precios y stock
    └── escanear_codigo.html# Lector QR con cámara web y validación en caja
```

---

## 5. Instalación y Ejecución Local

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/facugarcilazo/TFG_Garcilazo_JuanFacundo.git
   cd "Proyecto Final Seminario Informatica"
   ```

2. **Crear y activar entorno virtual:**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Inicializar y poblar base de datos:**
   ```bash
   python seed.py
   ```

5. **Iniciar el servidor web:**
   ```bash
   python app.py
   ```
   *(En Windows también se puede iniciar haciendo doble clic en `run.bat`)*

6. **Abrir en el navegador:**
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 6. Cuentas de Prueba Pre-cargadas

Todas las cuentas de prueba comparten la contraseña **`12345`**:

| Rol | Correo Electrónico | Contraseña | Descripción |
| :--- | :--- | :--- | :--- |
| **Comprador (Cliente)** | `cliente1@prueba.com` | `12345` | Permite armar listas, comparar supermercados y generar cupones QR. |
| **Comercio (Mercado 1)** | `mercadoeco+@prueba.com` | `12345` | Administrador de "Mercado Eco+". Acceso a BI, edición de precios/stock y escáner QR. |
| **Comercio (Mercado 2)** | `mercadototo@prueba.com` | `12345` | Administrador de "Mercado Toto". Comercio competidor. |

---

## 7. Automatización y Control de Versiones

- `subir_a_github.bat`: Script de Windows para sincronizar rápidamente cambios hacia la rama `main` de GitHub.
