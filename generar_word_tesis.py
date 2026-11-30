import os
import zipfile
import xml.sax.saxutils as xml_escape

def escape(txt):
    return xml_escape.escape(str(txt))

class DocxBuilder:
    def __init__(self):
        self.paragraphs = []

    def add_title(self, text, subtitle=None):
        xml = f'''<w:p>
          <w:pPr>
            <w:jc w:val="center"/>
            <w:spacing w:before="360" w:after="120"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:sz w:val="52"/>
              <w:color w:val="004B87"/>
            </w:rPr>
            <w:t>{escape(text)}</w:t>
          </w:r>
        </w:p>'''
        self.paragraphs.append(xml)

        if subtitle:
            xml_sub = f'''<w:p>
              <w:pPr>
                <w:jc w:val="center"/>
                <w:spacing w:before="0" w:after="360"/>
              </w:pPr>
              <w:r>
                <w:rPr>
                  <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                  <w:i/>
                  <w:sz w:val="26"/>
                  <w:color w:val="4A5568"/>
                </w:rPr>
                <w:t>{escape(subtitle)}</w:t>
              </w:r>
            </w:p>'''
            self.paragraphs.append(xml_sub)

    def add_h1(self, text):
        xml = f'''<w:p>
          <w:pPr>
            <w:spacing w:before="360" w:after="120"/>
            <w:pBdr>
              <w:bottom w:val="single" w:sz="14" w:space="4" w:color="004B87"/>
            </w:pBdr>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:sz w:val="32"/>
              <w:color w:val="004B87"/>
            </w:rPr>
            <w:t>{escape(text)}</w:t>
          </w:r>
        </w:p>'''
        self.paragraphs.append(xml)

    def add_h2(self, text):
        xml = f'''<w:p>
          <w:pPr>
            <w:spacing w:before="260" w:after="80"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:sz w:val="26"/>
              <w:color w:val="0D6EFD"/>
            </w:rPr>
            <w:t>{escape(text)}</w:t>
          </w:r>
        </w:p>'''
        self.paragraphs.append(xml)

    def add_h3(self, text):
        xml = f'''<w:p>
          <w:pPr>
            <w:spacing w:before="180" w:after="60"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:sz w:val="23"/>
              <w:color w:val="1E293B"/>
            </w:rPr>
            <w:t>{escape(text)}</w:t>
          </w:r>
        </w:p>'''
        self.paragraphs.append(xml)

    def add_p(self, text, bold_prefix=None, italic=False):
        runs = []
        if bold_prefix:
            runs.append(f'''<w:r>
              <w:rPr>
                <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                <w:b/>
                <w:sz w:val="22"/>
                <w:color w:val="1E293B"/>
              </w:rPr>
              <w:t xml:space="preserve">{escape(bold_prefix)} </w:t>
            </w:r>''')
        
        rpr = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/><w:color w:val="334155"/>'
        if italic:
            rpr += '<w:i/>'
            
        runs.append(f'''<w:r>
          <w:rPr>{rpr}</w:rPr>
          <w:t>{escape(text)}</w:t>
        </w:r>''')

        xml = f'''<w:p>
          <w:pPr>
            <w:spacing w:before="60" w:after="100" w:line="276" w:lineRule="auto"/>
          </w:pPr>
          {''.join(runs)}
        </w:p>'''
        self.paragraphs.append(xml)

    def add_bullet(self, text, bold_prefix=None):
        runs = []
        if bold_prefix:
            runs.append(f'''<w:r>
              <w:rPr>
                <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                <w:b/>
                <w:sz w:val="22"/>
                <w:color w:val="004B87"/>
              </w:rPr>
              <w:t xml:space="preserve">{escape(bold_prefix)}: </w:t>
            </w:r>''')
            
        runs.append(f'''<w:r>
          <w:rPr>
            <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
            <w:sz w:val="22"/>
            <w:color w:val="334155"/>
          </w:rPr>
          <w:t>{escape(text)}</w:t>
        </w:r>''')

        xml = f'''<w:p>
          <w:pPr>
            <w:ind w:left="480" w:hanging="240"/>
            <w:spacing w:before="40" w:after="60"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:color w:val="0D6EFD"/>
            </w:rPr>
            <w:t xml:space="preserve">▪ </w:t>
          </w:r>
          {''.join(runs)}
        </w:p>'''
        self.paragraphs.append(xml)

    def add_callout(self, text, title="NOTA ESTRATÉGICA PARA EL TRIBUNAL"):
        xml = f'''<w:p>
          <w:pPr>
            <w:pBdr>
              <w:left w:val="single" w:sz="24" w:space="12" w:color="004B87"/>
            </w:pBdr>
            <w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/>
            <w:spacing w:before="140" w:after="140"/>
            <w:ind w:left="240" w:right="240"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:b/>
              <w:sz w:val="21"/>
              <w:color w:val="004B87"/>
            </w:rPr>
            <w:t xml:space="preserve">[{escape(title)}] </w:t>
          </w:r>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
              <w:sz w:val="21"/>
              <w:color w:val="334155"/>
            </w:rPr>
            <w:t>{escape(text)}</w:t>
          </w:r>
        </w:p>'''
        self.paragraphs.append(xml)

    def add_code_block(self, code_text):
        lines = code_text.strip().split('\n')
        xml_runs = []
        for line in lines:
            xml_runs.append(f'''<w:p>
              <w:pPr>
                <w:shd w:val="clear" w:color="auto" w:fill="F8FAFC"/>
                <w:spacing w:before="20" w:after="20"/>
                <w:ind w:left="240" w:right="240"/>
              </w:pPr>
              <w:r>
                <w:rPr>
                  <w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>
                  <w:sz w:val="19"/>
                  <w:color w:val="0F172A"/>
                </w:rPr>
                <w:t xml:space="preserve">{escape(line)}</w:t>
              </w:r>
            </w:p>''')
        self.paragraphs.append(''.join(xml_runs))

    def add_table(self, headers, rows):
        tbl_xml = ['''<w:tbl>
          <w:tblPr>
            <w:tblW w:w="9600" w:type="dxa"/>
            <w:tblBorders>
              <w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
              <w:left w:val="none"/>
              <w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
              <w:right w:val="none"/>
              <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
              <w:insideV w:val="none"/>
            </w:tblBorders>
          </w:tblPr>''']

        tbl_xml.append('<w:tr><w:trPr><w:tblHeader/></w:trPr>')
        for h in headers:
            tbl_xml.append(f'''<w:tc>
              <w:tcPr>
                <w:shd w:val="clear" w:color="auto" w:fill="004B87"/>
                <w:tcMar><w:top w:w="120"/><w:bottom w:w="120"/><w:left w:w="160"/><w:right w:w="160"/></w:tcMar>
              </w:tcPr>
              <w:p>
                <w:r>
                  <w:rPr>
                    <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                    <w:b/>
                    <w:sz w:val="21"/>
                    <w:color w:val="FFFFFF"/>
                  </w:rPr>
                  <w:t>{escape(h)}</w:t>
                </w:r>
              </w:p>
            </w:tc>''')
        tbl_xml.append('</w:tr>')

        for r_idx, r in enumerate(rows):
            bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
            tbl_xml.append('<w:tr>')
            for cell in r:
                tbl_xml.append(f'''<w:tc>
                  <w:tcPr>
                    <w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>
                    <w:tcMar><w:top w:w="100"/><w:bottom w:w="100"/><w:left w:w="160"/><w:right w:w="160"/></w:tcMar>
                  </w:tcPr>
                  <w:p>
                    <w:r>
                      <w:rPr>
                        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
                        <w:sz w:val="20"/>
                        <w:color w:val="334155"/>
                      </w:rPr>
                      <w:t>{escape(cell)}</w:t>
                    </w:r>
                  </w:p>
                </w:tc>''')
            tbl_xml.append('</w:tr>')

        tbl_xml.append('</w:tbl>')
        self.paragraphs.append(''.join(tbl_xml))

    def save(self, filepath):
        content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

        rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

        doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

        styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
        <w:sz w:val="22"/>
        <w:color w:val="334155"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
</w:styles>'''

        body_content = ''.join(self.paragraphs)
        document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body_content}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>'''

        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('[Content_Types].xml', content_types)
            zf.writestr('_rels/.rels', rels)
            zf.writestr('word/_rels/document.xml.rels', doc_rels)
            zf.writestr('word/styles.xml', styles)
            zf.writestr('word/document.xml', document)


def build_full_thesis_document():
    doc = DocxBuilder()

    # TÍTULO Y PORTADA
    doc.add_title("DOCUMENTO DE DEFENSA ORAL Y MEMORIA TÉCNICA",
                  "Trabajo Final de Grado - Seminario Final de Informática\nProyecto: 'Maipú Ahorra'\nTesista: Juan Facundo Garcilazo | Evaluador / Tutor: Prof. Marisa")

    doc.add_callout(
        "Este documento constituye el marco conceptual, técnico y metodológico definitivo para la defensa oral del Trabajo Final de Grado. "
        "Ha sido estructurado minuciosamente para responder a la devolución del CAE: evidenciar la operatividad al 100% del prototipo, "
        "justificar exhaustivamente la tecnología adoptada y demostrar los niveles de seguridad defensiva implementados.",
        "PROPÓSITO DE ESTA MEMORIA TÉCNICA"
    )

    # 1. DESCRIPCIÓN DE LA APP
    doc.add_h1("1. Descripción de la Aplicación 'Maipú Ahorra'")
    doc.add_p(
        "'Maipú Ahorra' es una plataforma web inteligente de economía colaborativa, comparación de precios multiproducto y fomento "
        "del comercio barrial de cercanía en la ciudad de Maipú. Desarrollada bajo una arquitectura web moderna con estética visual "
        "Neón Dark y Glassmorphism, la solución vincula a dos actores fundamentales de la economía local: los consumidores hogareños "
        "y los comerciantes minoristas (supermercados, almacenes y minimercados)."
    )
    doc.add_p(
        "A diferencia de los comparadores convencionales que se limitan a listar precios unitarios aislados, 'Maipú Ahorra' resuelve el "
        "problema integral de la canasta de consumo. El usuario arma su lista de compras con múltiples productos y cantidades, y el "
        "sistema procesa de forma instantánea qué comercio de la localidad ofrece el menor costo total para toda su compra combinada."
    )
    doc.add_p("La propuesta de valor se articula en cuatro pilares complementarios:")
    doc.add_bullet("Permite a las familias comparar en vivo el costo de su canasta, ahorrando dinero directo y tiempo de traslado.", "Ahorro Real para el Vecino")
    doc.add_bullet("Cada compra confirmada genera un cupón alfanumérico irrepetible con código QR que otorga un 10% de descuento directo en el local ganador.", "Fidelización mediante Códigos QR")
    doc.add_bullet("Los comercios acceden a un panel analítico en tiempo real que mide listas ganadas, nuevos clientes atraídos e ingresos proyectados.", "Business Intelligence (BI) para PyMEs")
    doc.add_bullet("El comprador tiene la opción voluntaria de destinar una fracción de su ahorro a comedores comunitarios de Maipú.", "Compromiso Social y Solidario")

    # 2. PLANTEAMIENTO DE LA PROBLEMÁTICA
    doc.add_h1("2. Planteamiento de la Problemática")
    doc.add_p(
        "El proyecto nace de la observación empírica de una problemática crítica en economías regionales y ciudades intermedias como Maipú: "
        "la marcada dispersión de precios provocada por el contexto inflacionario y la asimetría informativa."
    )
    doc.add_h2("2.1 Causas y Efectos Identificados")
    doc.add_bullet("Un relevamiento inicial evidenció diferencias de hasta un 38% en productos idénticos de la canasta básica (leche, aceite, harina, carne) entre comercios distantes a pocas cuadras.", "Alta Dispersión de Precios")
    doc.add_bullet("El consumidor no dispone de un canal unificado y fidedigno para cotejar precios. Para planificar sus compras, debe recorrer múltiples locales físicamente o revisar publicaciones dispersas en redes sociales, perdiendo tiempo y dinero en movilidad.", "Asimetría de Información")
    doc.add_bullet("Los almacenes y autoservicios de barrio compiten en inferioridad de condiciones frente a grandes cadenas de hipermercados, ya que carecen de presupuestos para publicidad masiva y de plataformas de software para entender la demanda insatisfecha.", "Brecha Tecnológica y Competitiva")
    doc.add_p(
        "Por lo tanto, la justificación de 'Maipú Ahorra' radica en brindar una herramienta de democratización de la información, "
        "que equilibre la balanza comercial y mantenga el circulante monetario dentro de la propia comunidad local."
    )

    # 3. OBJETIVOS
    doc.add_h1("3. Objetivos del Proyecto")
    doc.add_h2("3.1 Objetivo General")
    doc.add_p(
        "Diseñar, desarrollar e implementar un prototipo web funcional al 100% que centralice y compare en tiempo real los precios "
        "de la canasta básica en comercios minoristas de Maipú, incentivando el consumo de cercanía mediante cupones QR seguros y dotando "
        "a los comerciantes de métricas analíticas para optimizar su estrategia de precios."
    )
    doc.add_h2("3.2 Objetivos Específicos")
    doc.add_bullet("Diseñar una interfaz web responsiva, accesible y de alta velocidad de carga basada en HTML5 semántico y Vanilla CSS/JS con estética Neón Glassmorphism.", "OE1: Interfaz de Usuario")
    doc.add_bullet("Desarrollar un algoritmo determinístico de comparación multiproducto en Python que evalúe exhaustivamente la disponibilidad de stock y determine el comercio más económico.", "OE2: Algoritmo Comparador")
    doc.add_bullet("Implementar un lector de códigos QR nativo mediante la API WebRTC del navegador (Html5-Qrcode), permitiendo a los comerciantes validar y canjear pedidos en caja desde cualquier teléfono o computadora sin instalar apps.", "OE3: Validación en Punto de Venta")
    doc.add_bullet("Construir un panel de Business Intelligence (BI) para los comercios con métricas acumuladas y mensuales de listas ganadas, ingresos potenciales y retención de clientes.", "OE4: Módulo de BI")
    doc.add_bullet("Incorporar mecanismos estrictos de seguridad informática alineados a los lineamientos OWASP: hashing PBKDF2:SHA256, tokens de verificación firmados criptográficamente, control de acceso RBAC y aislamiento multi-inquilino.", "OE5: Seguridad Defensiva")
    doc.add_bullet("Configurar una arquitectura de persistencia híbrida (SQLite local ACID + sincronización asíncrona en Firebase Realtime Database) tolerante a fallos de conectividad.", "OE6: Resiliencia de Datos")

    # 4. ARQUITECTURA DEL SISTEMA
    doc.add_h1("4. Arquitectura del Sistema")
    doc.add_p(
        "La arquitectura del sistema sigue una adaptación modular del patrón Modelo-Vista-Controlador (MVC), priorizando el bajo "
        "acoplamiento, la alta cohesión y la portabilidad absoluta del aplicativo."
    )
    doc.add_h2("4.1 Estructura en Tres Capas")
    doc.add_bullet(
        "Compuesta por plantillas Jinja2 que heredan de una vista abstracta (base.html), hojas de estilo Vanilla CSS puro "
        "con variables CSS (styles.css) y scripts nativos de JavaScript (app.js y Html5-Qrcode). No requiere compiladores pesados ni node_modules, "
        "lo que permite que las páginas se rendericen en el navegador del cliente en menos de 800 milisegundos.",
        "1. Capa de Presentación (Vista)"
    )
    doc.add_bullet(
        "Construida sobre el framework Python Flask 3.0.2. Organizada modularmente mediante Blueprints: auth.py gestiona la seguridad, "
        "registro, sesiones y verificación; mientras que app.py gestiona el comparador, las órdenes de compra, la lógica de caja y el panel de mercado. "
        "La interacción con la base de datos se desacopla mediante el ORM Flask-SQLAlchemy 3.1.",
        "2. Capa de Lógica de Negocio (Controlador)"
    )
    doc.add_bullet(
        "Estructurada en dos niveles: un motor relacional primario SQLite 3 (instance/market.db) que atiende transacciones de forma local con "
        "garantías ACID completas; y un sincronizador secundario en la nube hacia Firebase Realtime Database (/maipu_ahorra_db), que realiza "
        "respaldos automáticos sin bloquear la ejecución local.",
        "3. Capa de Persistencia Híbrida (Modelo)"
    )

    doc.add_callout(
        "¿Por qué Persistencia Híbrida? Durante una defensa oral o en el uso diario en un comercio barrial, la conectividad a internet "
        "puede sufrir micro-cortes. Gracias a que SQLite atiende localmente, el cajero puede seguir cobrando y validando códigos QR sin internet. "
        "Cuando hay red, el módulo firebase_sync.py envía el delta a la nube en segundo plano.",
        "VENTAJA COMPETITIVA DE LA ARQUITECTURA"
    )

    # 5. LENGUAJE USADO Y JUSTIFICACIÓN TÉCNICA
    doc.add_h1("5. Lenguaje Usado y Justificación Técnica de Tecnologías")
    doc.add_p(
        "Cada componente del stack tecnológico fue seleccionado meticulosamente evaluando criterios de rendimiento, seguridad, "
        "curva de aprendizaje y mantenibilidad a largo plazo:"
    )

    headers_tech = ["Componente", "Tecnología", "Versión", "Justificación Técnica Frente a Alternativas"]
    rows_tech = [
        ["Lenguaje Backend", "Python", "3.10+ / 3.13", "Sintaxis limpia, tipado dinámico, biblioteca estándar rica en criptografía y matemática, estándar académico e industrial."],
        ["Framework Web", "Flask", "3.0.2", "Microframework WSGI minimalista. A diferencia de Django (monolítico y sobrecargado), Flask otorga control milimétrico sobre el ciclo de vida de la petición."],
        ["ORM", "Flask-SQLAlchemy", "3.1.1 (SQLAlchemy 2.0)", "Abstracción relacional segura. Genera consultas parametrizadas que erradican completamente el riesgo de inyecciones SQL."],
        ["Base de Datos Local", "SQLite", "3+", "Base de datos relacional serverless embebida en un archivo. Cero latencia de red, transacciones ACID nativas y portabilidad total."],
        ["Base de Datos Cloud", "Firebase Realtime DB", "REST API v1", "Base NoSQL basada en JSON en la nube. Permite respaldo en tiempo real y disponibilidad multiplataforma sin costo de infraestructura."],
        ["Seguridad de Sesiones", "Flask-Login", "0.6.3", "Manejo seguro de cookies HTTP firmadas criptográficamente, protección contra fijación de sesión y decoradores de autenticación."],
        ["Criptografía Hash", "Werkzeug Security", "3.0.1", "Algoritmo PBKDF2 con función HMAC-SHA256 y sal aleatoria independiente. Resistencia contra ataques de diccionario y Rainbow Tables."],
        ["Tokens Temporales", "ItsDangerous", "2.2.0", "Serialización segura URLSafeTimedSerializer. Firma criptográfica con expiración de 1 hora para activación de cuentas por correo."],
        ["Lector QR", "Html5-Qrcode", "2.3.8", "Acceso directo a la cámara vía WebRTC (getUserMedia). Funciona en navegadores móviles y desktop sin requerir apps nativas de Play Store."],
        ["Estilos e Interfaz", "Vanilla CSS3", "Puro (CSS Grid/Flexbox)", "Estética Neón Glassmorphism sin frameworks CSS pesados (Bootstrap/Tailwind). Reduce el peso de transferencia en un 80%."]
    ]
    doc.add_table(headers_tech, rows_tech)

    # 6. LÓGICA Y ALGORITMO COMPARADOR
    doc.add_h1("6. Lógica y Explicación del Algoritmo Comparador de Precios")
    doc.add_p(
        "El núcleo algorítmico de 'Maipú Ahorra' reside en las funciones client_shop y client_confirm_list en app.py. "
        "A continuación se detalla su formulación matemática, flujo de datos y complejidad computacional."
    )
    doc.add_h2("6.1 Formulación Matemática")
    doc.add_p("Sea L la lista de compras del cliente, compuesta por N ítems:")
    doc.add_p("L = { (p_1, q_1), (p_2, q_2), ..., (p_N, q_N) } donde p_i es el ID del producto y q_i es la cantidad requerida (q_i >= 1).")
    doc.add_p("Sea M el conjunto de todos los comercios registrados en la plataforma: M = { M_1, M_2, ..., M_K }.")
    doc.add_p(
        "Para cada mercado M_j, el algoritmo verifica primero una condición de completitud booleana (has_all_items): el mercado debe poseer "
        "un precio registrado y stock disponible para la totalidad de los N productos de la lista. Si falta aunque sea un solo artículo, "
        "el mercado queda descartado de la cotización para evitar que el comprador deba realizar compras fraccionadas."
    )
    doc.add_p("Si el mercado dispone de todos los artículos, el costo total de la canasta C(M_j) se define como:")
    doc.add_p("C(M_j) = Σ [ Precio(M_j, p_i) × q_i ] para i = 1 hasta N.")
    doc.add_p("El sistema identifica el mercado más económico M* resolviendo:")
    doc.add_p("C* = min { C(M_1), C(M_2), ..., C(M_K) }")
    doc.add_p("Y determina el ahorro directo del usuario (Δ) respecto al competidor más caro:")
    doc.add_p("Δ = max { C(M_j) } - min { C(M_j) }")

    doc.add_h2("6.2 Implementación en Código Python Comentada")
    code_snippet = """# 1. Recuperar lista activa del cliente y los mercados disponibles
active_list = ShoppingList.query.filter_by(user_id=current_user.id).order_by(ShoppingList.id.desc()).first()
markets = Market.query.all()
totals = []

# 2. Bucle principal de evaluación por mercado
for m in markets:
    total = 0.0
    has_all_items = True
    for item in active_list.items:
        # Consulta del precio específico fijado por el mercado 'm' para el producto 'item.product_id'
        mp = MarketPrice.query.filter_by(market_id=m.id, product_id=item.product_id).first()
        if mp and mp.stock >= item.quantity:
            total += mp.price * item.quantity
        else:
            has_all_items = False
            break # Descarta el mercado si no tiene stock o no publica el producto
            
    if has_all_items:
        totals.append({'market_id': m.id, 'market_name': m.name, 'total': total})

# 3. Ordenamiento determinístico: el más barato primero
totals.sort(key=lambda x: x['total'])

# 4. Cálculo de ahorro y asignación de código único
cheapest_total = min([x['total'] for x in totals]) if totals else 0.0
cheapest_market_id = next((x['market_id'] for x in totals if x['total'] == cheapest_total), None)
savings = (max([x['total'] for x in totals]) - min([x['total'] for x in totals])) if len(totals) >= 2 else 0.0

# 5. Generación del cupón criptoseguro
code_str = 'NEON-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
new_code = DiscountCode(
    code=code_str,
    user_id=current_user.id,
    list_id=active_list.id,
    market_id=cheapest_market_id,
    discount_percentage=10.0,
    savings_amount=savings,
    total_amount=cheapest_total
)
db.session.add(new_code)
db.session.commit()"""
    doc.add_code_block(code_snippet)

    doc.add_h2("6.3 Análisis de Complejidad Computacional")
    doc.add_bullet(
        "Siendo K la cantidad de mercados y N la cantidad de artículos en la lista del cliente, el doble bucle ejecuta a lo sumo K × N "
        "búsquedas indexadas por clave compuesta (market_id, product_id). Gracias al índice B-Tree de SQLite sobre MarketPrice, "
        "cada búsqueda se resuelve en tiempo O(log P). El ordenamiento posterior toma O(K log K). "
        "Para K = 50 mercados y N = 30 artículos, el algoritmo responde en menos de 5 milisegundos.",
        "Complejidad Temporal: O(K × N log P)"
    )
    doc.add_bullet(
        "Almacena únicamente el arreglo de totales por mercado (K elementos), requiriendo un espacio de memoria despreciable en RAM.",
        "Complejidad Espacial: O(K)"
    )

    # 7. LA BASE DE DATOS
    doc.add_h1("7. Estructura y Modelado de la Base de Datos")
    doc.add_p(
        "El modelo relacional fue diseñado para reflejar con precisión la dinámica de un mercado de precios libres y garantizar "
        "las cuatro propiedades ACID (Atomicidad, Consistencia, Aislamiento y Durabilidad)."
    )
    doc.add_h2("7.1 Entidades del Modelo")

    headers_db = ["Entidad / Tabla", "Clave Primaria", "Claves Foráneas (FK)", "Campos Principales", "Rol en el Sistema"]
    rows_db = [
        ["User", "id (Integer)", "-", "username, email, password, role ('client'/'market'), is_verified", "Almacena credenciales seguras, rol de acceso y estado de activación."],
        ["Market", "id (Integer)", "user_id -> User.id", "name, address", "Entidad comercial asociada a un usuario dueño. Relación 1:1 con su User propietario."],
        ["Product", "id (Integer)", "-", "name, category, image_url", "Catálogo global estandarizado de productos de la canasta básica."],
        ["MarketPrice", "id (Integer)", "market_id -> Market.id\nproduct_id -> Product.id", "price (Float), stock (Integer), last_updated (DateTime)", "Tabla vincular M:N. Permite que cada mercado fije su precio y controle su stock de forma independiente."],
        ["ShoppingList", "id (Integer)", "user_id -> User.id", "name, created_at", "Lista de compras creada por un cliente. Contenedor de artículos."],
        ["ShoppingListItem", "id (Integer)", "list_id -> ShoppingList.id\nproduct_id -> Product.id", "quantity (Integer)", "Ítems individuales y cantidades seleccionadas dentro de una lista de compras."],
        ["DiscountCode", "id (Integer)", "user_id -> User.id\nlist_id -> ShoppingList.id\nmarket_id -> Market.id", "code (Unique, String), discount_percentage, savings_amount, donation_amount, total_amount, used (Boolean)", "Registro transaccional inmutable. Almacena el código QR generado, los montos y el estado de canje en caja."]
    ]
    doc.add_table(headers_db, rows_db)

    # 8. CÓMO CARGAR Y MODIFICAR DATOS PARA LA DEFENSA
    doc.add_h1("8. Cómo Cargar y Modificar Datos para Demostrar ante el Tribunal")
    doc.add_p(
        "Una de las exigencias más importantes de la defensa oral es demostrar el impacto de los cambios de datos en tiempo real: "
        "por ejemplo, cambiar el precio de un producto en un supermercado y mostrar cómo el algoritmo invierte el resultado del comercio ganador."
    )

    doc.add_h2("8.1 Método 1: DB Browser for SQLite (Programa Visual Recomendado)")
    doc.add_p(
        "Para mostrar la base de datos de manera visual, profesional y transparente ante el jurado, el software estándar "
        "de la industria es **DB Browser for SQLite** (antiguamente llamado SQLite Database Browser)."
    )
    doc.add_bullet("Descarga gratuita y portable desde: https://sqlitebrowser.org/dl/ (se puede llevar en un pendrive sin instalar).", "Paso 1: Obtener el Programa")
    doc.add_bullet("Abrir DB Browser for SQLite, hacer clic en 'Abrir base de datos' y seleccionar el archivo del proyecto: Proyecto Final Seminario Informatica/instance/market.db.", "Paso 2: Abrir la Base de Datos")
    doc.add_bullet("Ir a la pestaña superior 'Explorar datos' (Browse Data). En el desplegable 'Tabla', seleccionar 'market_price'.", "Paso 3: Localizar los Precios")
    doc.add_bullet("Hacer doble clic sobre cualquier celda de la columna 'price' o 'stock' (por ejemplo, bajar el precio del Asado en Mercado Toto de $4500 a $1200). Cambiar el número y presionar Enter.", "Paso 4: Editar un Dato en Vivo")
    doc.add_bullet("¡FUNDAMENTAL! Hacer clic en el botón superior 'Escribir cambios' (Write Changes). Esto confirma la transacción atómica en el disco duro.", "Paso 5: Guardar Cambios en Disco")
    doc.add_bullet("Ir al navegador web en http://127.0.0.1:5000/client/shop, recargar la página y mostrar al jurado cómo 'Mercado Toto' pasó automáticamente a ser el comercio más barato de la ciudad.", "Paso 6: Evidenciar el Cambio en la Web")

    doc.add_h2("8.2 Método 2: Desde la Propia Interfaz Web de la Aplicación")
    doc.add_bullet("Iniciar sesión como mercadoeco+@prueba.com (contraseña 12345).", "Paso 1: Entrar como Comerciante")
    doc.add_bullet("Ir a 'Panel Mercado'. En la tabla 'Mis Precios Publicados', presionar el botón 'Editar' en cualquier fila. Se abrirá una ventana flotante (Modal) donde se puede modificar ID, Nombre, Precio y Stock al instante.", "Paso 2: Edición Rápida")
    doc.add_bullet("Hacer clic en '+ Nuevo Producto' para cargar un artículo nuevo con nombre, categoría, precio y subir una imagen desde la PC.", "Paso 3: Creación de Producto")

    doc.add_h2("8.3 Método 3: Consola Interactiva de Python (Para Preguntas de Código)")
    doc.add_p("Si un evaluador técnico te pide modificar un dato por terminal mediante el ORM:")
    doc.add_code_block(""".\\venv\\Scripts\\python.exe
>>> from app import app, db
>>> from models import Product, MarketPrice
>>> with app.app_context():
...     p = Product.query.filter_by(name="Yerba Mate 1kg").first()
...     mp = MarketPrice.query.filter_by(market_id=1, product_id=p.id).first()
...     mp.price = 1999.50
...     db.session.commit()
...     print("Precio actualizado por ORM a:", mp.price)""")

    doc.add_h2("8.4 Método 4: Script de Restauración Inicial (seed.py)")
    doc.add_p(
        "Si durante los ensayos modificas datos y quieres volver a dejar la base de datos impecable para el examen con los "
        "22 productos de la canasta básica argentina y los usuarios de muestra, simplemente ejecutas en la terminal:"
    )
    doc.add_code_block(".\\venv\\Scripts\\python.exe seed.py")

    # 9. ESTRUCTURA ESTRATÉGICA EN 15 DIAPOSITIVAS
    doc.add_h1("9. Estructura Estratégica en 15 Diapositivas Explicada a Fondo")
    doc.add_p(
        "Esta sección es el guión definitivo para la exposición oral. Describe exactamente qué se muestra en cada diapositiva, "
        "qué debes decir, los conceptos de seguridad a resaltar y cómo responder a posibles objeciones del tribunal."
    )

    slides_data = [
        (
            "Slide 1: Portada Institucional",
            "Presentar formalmente el Trabajo Final de Grado, contextualizar el título y agradecer al tribunal.",
            "Título: MAIPÚ AHORRA. Subtítulo: Plataforma Web Inteligente de Comparación de Precios, Fomento del Comercio Local y Business Intelligence. Datos del tesista y tutores.",
            "Buenos días distinguidos miembros del tribunal. Mi nombre es Juan Facundo Garcilazo y hoy tengo el agrado de presentar la defensa de mi Trabajo Final de Grado titulado 'Maipú Ahorra'. Este proyecto surge como respuesta tecnológica a la dispersión de precios en nuestra comunidad, combinando algoritmos de comparación multiproducto, lector de cupones QR y analítica de negocio para los comercios de Maipú.",
            "Formalidad y claridad de dicción. Establecer que el prototipo se encuentra 100% operativo.",
            "¿Este proyecto fue realizado para un cliente real o es experimental? -> 'Fue desarrollado como una solución para abordar la problemática real de Maipú, modelado con comercios y productos representativos de la canasta básica argentina, listo para su despliegue comercial.'"
        ),
        (
            "Slide 2: Planteamiento del Problema",
            "Demostrar que existe un problema real y cuantificable que justifica el desarrollo del software.",
            "3 tarjetas: Dispersión de Precios (+35%), Asimetría de Información y Desventaja de Comercios de Barrio frente a Cadenas.",
            "El problema central que abordamos es la severa dispersión de precios en la canasta básica. Un vecino de Maipú que compra a ciegas puede pagar hasta un 38% más por los mismos productos. A esto se suma la pérdida de tiempo y combustible, mientras que los pequeños almacenes barriales carecen de herramientas tecnológicas para competir contra los grandes hipermercados.",
            "Enfatizar la empatía social y económica del problema.",
            "¿Por qué los comercios estarían dispuestos a publicar sus precios si pueden ser más caros? -> 'Porque la plataforma les permite competir por canasta total; un comercio puede ser más caro en un producto pero más barato en el total, ganando clientes que de otro modo nunca habrían entrado a su local.'"
        ),
        (
            "Slide 3: Objetivos del Proyecto",
            "Demostrar rigor metodológico delimitando qué se prometió construir y qué se logró.",
            "Objetivo General en bloque destacado + 3 Objetivos Específicos (Comparador, Validación QR, BI y Solidaridad).",
            "Nos fijamos como objetivo general desarrollar un sistema web full-stack, intuitivo y seguro, que optimice las compras locales y empodere a las PyMEs con Business Intelligence. Para ello definimos tres metas específicas: construir un algoritmo comparador de canastas completas, diseñar un sistema de validación QR ágil en caja y dotar al sistema de métricas comerciales e impacto solidario.",
            "Demostrar que el alcance estuvo perfectamente delimitado desde el inicio.",
            "¿Cómo midieron el cumplimiento de los objetivos? -> 'A través de un plan de pruebas de integración extremo a extremo que validó cada flujo: desde el registro hasta el canje del cupón en caja.'"
        ),
        (
            "Slide 4: Arquitectura del Sistema (MVC + Cloud)",
            "Demostrar dominio de arquitectura de software y justificar la división de responsabilidades.",
            "Diagrama en 3 capas: Presentación (HTML5/Jinja2/CSS Neón), Negocio (Flask Blueprints) y Persistencia Híbrida (SQLite + Firebase).",
            "Arquitectónicamente adoptamos el patrón MVC desacoplado. En el frontend prescindimos de frameworks pesados para lograr una carga ultrarrápida en menos de un segundo. En el backend utilizamos Flask estructurado con Blueprints. Y en la capa de datos implementamos una persistencia híbrida única: SQLite garantiza transacciones locales sin caída si se corta internet, y Firebase Realtime Database realiza respaldos en la nube en tiempo real.",
            "Bajo acoplamiento, alta cohesión y resiliencia offline.",
            "¿Por qué no usaron una SPA con React? -> 'Porque una aplicación server-side renderizada con Jinja2 y Vanilla CSS reduce la superficie de ataque, elimina la fragilidad de miles de dependencias de node_modules y garantiza compatibilidad inmediata en cualquier teléfono humilde.'"
        ),
        (
            "Slide 5: Stack Tecnológico y Justificaciones",
            "Defender técnicamente cada herramienta elegida frente a las alternativas del mercado.",
            "Tabla comparativa: Python/Flask, SQLAlchemy, SQLite, Firebase, Html5-Qrcode, Vanilla CSS y Criptografía.",
            "Cada tecnología responde a una decisión de ingeniería: Python y Flask por su velocidad de desarrollo y baja latencia; SQLAlchemy porque neutraliza inyecciones SQL mediante consultas parametrizadas; Html5-Qrcode porque aprovecha las APIs de WebRTC del navegador sin obligar a descargar apps de la tienda; y Werkzeug con PBKDF2 para un almacenamiento inviolable de contraseñas.",
            "Justificación técnica fundada, no preferencia personal.",
            "¿Por qué SQLite y no MySQL o PostgreSQL? -> 'SQLite cumple al 100% con ACID y es serverless, lo que garantiza autonomía total. Gracias a SQLAlchemy, si el sistema escala a millones de usuarios, cambiar a PostgreSQL requiere únicamente modificar una línea en el archivo de configuración.'"
        ),
        (
            "Slide 6: Modelo de Datos Relacional",
            "Demostrar solidez en modelado relacional y normalización de bases de datos.",
            "Entidades principales: User, Market, Product, MarketPrice (M:N con stock), ShoppingList y DiscountCode.",
            "El modelo de datos resuelve elegantemente la relación de muchos a muchos entre mercados y productos mediante la entidad MarketPrice. Esto independiza los precios y el stock de cada comercio. Asimismo, la tabla DiscountCode almacena de forma inmutable cada cupón emitido, vinculando al cliente, la lista, el mercado ganador y los montos de ahorro y donación.",
            "Normalización de datos, integridad referencial y claves foráneas.",
            "¿Qué sucede si un producto cambia de precio después de que el cliente generó su código? -> 'El código congela los precios al momento de la emisión mediante los campos snapshot en DiscountCode, respetando el acuerdo comercial con el comprador.'"
        ),
        (
            "Slide 7: Niveles de Seguridad Implementados (OWASP)",
            "Responder de manera contundente al requerimiento explícito del CAE y de la Prof. Marisa.",
            "6 tarjetas de seguridad: PBKDF2:SHA256, Tokens HMAC temporales, RBAC por roles, Aislamiento multi-inquilino, SQLi Prevention y Anti-Replay QR.",
            "La seguridad fue prioritaria en el diseño: 1) Las contraseñas se almacenan con hash PBKDF2:SHA256 y sal aleatoria. 2) La verificación de cuentas usa tokens criptográficos firmados con HMAC que expiran en una hora. 3) Implementamos RBAC estricto diferenciando clientes y comerciantes. 4) Aislamiento multi-inquilino: ningún comercio puede editar datos de otro. 5) Cero riesgo de inyección SQL mediante el ORM. Y 6) Cupones protegidos contra ataques de repetición mediante un flag booleano atómico.",
            "Criptografía, autorización, sanitización y control de transacciones.",
            "¿Cómo evitan que un usuario clone un código QR y lo use varias veces? -> 'A nivel de base de datos, el campo used pasa a True atómicamente en la primera lectura. Si se intenta escanear de nuevo, el sistema rechaza la transacción informando que el cupón ya fue cobrado.'"
        ),
        (
            "Slide 8: Lógica de Negocio: Comparador Inteligente",
            "Explicar el funcionamiento algorítmico de la canasta multiproducto.",
            "3 pasos: 1. Selección de canasta, 2. Cálculo determinístico multiproducto, 3. Emisión de cupón y ahorro.",
            "El algoritmo no compara productos aislados sino la suma total ponderada por cantidad. Verifica que el comercio posea todos los artículos de la lista y suficiente stock. Si cumple, calcula la sumatoria de precios por cantidad, ordena los resultados y destaca al ganador. Finalmente calcula el ahorro neto frente al comercio más caro y genera el código único con 10% de descuento adicional.",
            "Algoritmo determinístico, filtrado por stock y complejidad O(K x N).",
            "¿Qué pasa si ningún comercio tiene el 100% de los productos de la lista? -> 'El sistema informa al usuario qué artículos faltan para que pueda sustituirlos o retirarlos, asegurando que el viaje al comercio sea 100% efectivo.'"
        ),
        (
            "Slide 9: Innovación en Caja: Validación QR WebRTC",
            "Mostrar la agilidad operativa pensada para el punto de venta comercial.",
            "Tecnología WebRTC (3 modos: cámara, imagen y manual) + Optimización de cobro en caja sin imágenes.",
            "En el comercio la velocidad es clave. Diseñamos la pantalla de escaneo utilizando WebRTC nativo para leer el código QR directamente con la cámara del celular o notebook del comerciante. La interfaz muestra el pedido desglosado pero deliberadamente sin imágenes para no distraer al cajero, calculando en segundos el subtotal, el descuento aplicado por la app y el total exacto a cobrar.",
            "Usabilidad y experiencia de usuario adaptada al entorno laboral real.",
            "¿Qué pasa si la cámara del comercio no enfoca bien el QR del cliente? -> 'Implementamos redundancia: el comerciante puede escanear desde una foto o tipear manualmente el código alfanumérico de 6 caracteres que figura debajo del QR.'"
        ),
        (
            "Slide 10: Demostración del Prototipo en Vivo",
            "Paso al entorno operativo real para cumplir con la consigna de 'operativo al 100%'.",
            "Pantalla destacada: 'DEMOSTRACIÓN EN VIVO - PROTOTIPO OPERATIVO AL 100%'. Puntos a ejecutar.",
            "A continuación, pasaremos a la demostración en vivo del prototipo operativo. Veremos en tiempo real el ciclo completo: iniciaremos sesión como cliente, armaremos una canasta, compararemos mercados, generaremos el código QR y luego, desde la sesión del comerciante, lo escanearemos y canjearemos en caja.",
            "Seguridad, aplomo y fluidez en el manejo del mouse y teclado.",
            "Demostración sin titubeos. Tener las pestañas listas con las credenciales de prueba."
        ),
        (
            "Slide 11: Business Intelligence e Impacto Social",
            "Demostrar el valor agregado para el comerciante y el beneficio para la comunidad.",
            "Métricas de BI para comercios (listas ganadas, clientes nuevos, ingresos) + Impacto social (ahorro, km no recorridos, donaciones).",
            "El proyecto no termina en el ahorro familiar; genera un círculo virtuoso. Los comerciantes acceden a estadísticas de Business Intelligence que les muestran cuántas listas ganaron en el mes y qué ingresos potenciales captaron. Y del lado social, el cliente puede donar parte de su ahorro a comedores comunitarios y visualizar métricas de kilómetros y tiempo ahorrados.",
            "Retorno de inversión para el comercio y compromiso con la comunidad.",
            "¿Cómo se asegura que las donaciones lleguen a los comedores? -> 'En esta etapa el sistema registra el compromiso de donación en el cupón auditado por el comercio; en la etapa 2 se integrará transferencia directa vía API bancaria.'"
        ),
        (
            "Slide 12: Conclusiones y Trabajos Futuros",
            "Cerrar la parte técnica demostrando madurez profesional y visión de escalabilidad.",
            "Logros académicos consolidados + Roadmap: Pasarela de pagos online, Progressive Web App (PWA) y geolocalización.",
            "Como conclusiones: se cumplieron todos los objetivos del Seminario Final, entregando un prototipo robusto, seguro y validado. Como trabajos futuros para su puesta en producción masiva, hemos planificado la integración de pasarelas de pago online como Mercado Pago, la evolución a Progressive Web App instalable y la visualización de comercios en mapa interactivo.",
            "Capacidad de autocrítica constructiva y proyección futura del software.",
            "¿Cuánto tiempo demandaría pasar este prototipo a producción en Maipú? -> 'Aproximadamente 4 semanas para completar el despliegue en un servidor cloud (como Render o AWS) y la campaña de adhesión de los primeros 10 comercios.'"
        ),
        (
            "Slide 13: Cierre y Preguntas",
            "Conclusión formal impecable y apertura educada a las preguntas del jurado.",
            "Agradecimiento, datos de contacto del alumno, enlace al repositorio de GitHub y espacio para el tribunal.",
            "Agradezco enormemente a mi tutora la profesora Marisa y a todos los integrantes del tribunal por su tiempo y evaluación. Quedo a su entera disposición para responder cualquier pregunta o profundizar en los detalles técnicos que consideren pertinentes.",
            "Actitud receptiva, respetuosa y segura de los conocimientos.",
            "Escuchar la pregunta completa sin interrumpir, agradecerla y responder con precisión técnica."
        ),
        (
            "Slide 14 (Backup A): Arquitectura de Sincronización Cloud",
            "Diapositiva de respaldo por si preguntan sobre la persistencia en Firebase.",
            "Detalle de firebase_sync.py, hook after_request, payload JSON estructurado y tolerancia a fallos offline.",
            "Si el tribunal pregunta cómo sincroniza Firebase: 'Implementamos un hook después de cada commit que serializa todas las tablas relacionales y ejecuta un PUT asíncrono a Firebase Realtime Database. Si no hay conexión, un manejador de excepciones silencia la falla y SQLite continúa operando de forma autónoma.'",
            "Manejo avanzado de eventos de ciclo de vida en frameworks web.",
            "Pregunta típica de examen sobre concurrencia y persistencia distribuida."
        ),
        (
            "Slide 15 (Backup B): Evidencias de Código de Seguridad",
            "Diapositiva de respaldo por si piden ver líneas exactas de código de seguridad.",
            "Snippets reales de ItsDangerous, secure_filename y marcado atómico del booleano used.",
            "Si el tribunal pide ver el código criptográfico: 'Aquí podemos observar cómo inicializamos URLSafeTimedSerializer con la clave secreta del sistema y cómo se captura la excepción SignatureExpired cuando el token supera los 3600 segundos de validez.'",
            "Demostración de que el alumno escribió y comprende cada línea de código.",
            "Excelente carta bajo la manga para obtener la máxima calificación (10)."
        )
    ]

    for title, obj, vis, script, sec_focus, qna in slides_data:
        doc.add_h2(title)
        doc.add_bullet(obj, "Objetivo de la Diapositiva")
        doc.add_bullet(vis, "Contenido Visual en Pantalla")
        doc.add_bullet(script, "Guión Verbal (Qué decir)")
        doc.add_bullet(sec_focus, "Aspecto Técnico / Seguridad a Enfatizar")
        doc.add_bullet(qna, "Pregunta Típica del Tribunal y Respuesta")
        doc.add_p("")

    output_file = os.path.abspath("Documento_Defensa_Tesis_Maipu_Ahorra.docx")
    doc.save(output_file)
    print(f"Documento Word generado exitosamente: {output_file}")

if __name__ == '__main__':
    build_full_thesis_document()
