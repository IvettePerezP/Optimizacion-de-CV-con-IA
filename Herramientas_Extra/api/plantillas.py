"""Habilidades y perfiles por oficio, y documentos laborales que se llenan en el navegador."""

# oficio: (perfil de ejemplo, habilidades)
OFICIOS = {
    "Mantenimiento industrial": ("Técnico en mantenimiento con 3 años en planta. Diagnostico fallas eléctricas y mecánicas y llevo el plan preventivo. Busco un puesto en una línea automatizada.",
        "Mantenimiento preventivo, Mantenimiento correctivo, Lectura de planos eléctricos, Neumática, Hidráulica, Programación de PLC, Soldadura, Bloqueo y etiquetado (LOTO), Alineación de motores, Control de refacciones"),
    "Programación": ("Desarrolladora web con proyectos en Python y JavaScript. Construyo APIs, escribo pruebas y documento lo que hago. Busco mi primer puesto en un equipo de producto.",
        "Python, JavaScript, SQL, Git, API REST, HTML y CSS, Pruebas unitarias, Docker, Depuración de errores, Documentación técnica"),
    "Soporte técnico": ("Técnico de soporte con 2 años atendiendo a 60 usuarios. Resuelvo fallas de equipo, red y cuentas, y explico sin tecnicismos. Busco un puesto en mesa de ayuda.",
        "Windows, Redes LAN, Active Directory, Mantenimiento de equipos, Impresoras, Microsoft 365, Sistema de tickets, Respaldo de información, Soporte remoto, Atención a usuarios"),
    "Administración": ("Auxiliar administrativa con experiencia en facturas, archivo y agenda. Ordeno procesos y cuido los detalles. Busco un puesto en una oficina con trato a proveedores.",
        "Excel, Facturación CFDI, Control de archivo, Manejo de agenda, Cuentas por pagar, Órdenes de compra, Caja chica, Redacción de correos, Captura de datos, Trato con proveedores"),
    "Contabilidad": ("Contador con experiencia en conciliaciones, impuestos y cierre mensual de pequeñas empresas. Busco un puesto donde pueda llevar la contabilidad completa.",
        "Conciliación bancaria, Declaraciones mensuales, CONTPAQi, Pólizas contables, CFDI, Estados financieros, Nómina, Excel con tablas dinámicas, Portal del SAT, Cierre mensual"),
    "Ventas": ("Vendedora con 4 años en mostrador y campo. Escucho, recomiendo lo que sirve y doy seguimiento hasta cerrar. Busco un puesto con cartera de clientes.",
        "Prospección, Cierre de ventas, Seguimiento a clientes, CRM, Negociación, Manejo de objeciones, Cotizaciones, Punto de venta, Conocimiento de producto, Reporte de ventas"),
    "Atención a clientes": ("Agente de atención con experiencia en llamadas y chat. Resuelvo dudas en el primer contacto y mantengo la calma. Busco un puesto en una empresa de servicios.",
        "Escucha activa, Resolución de quejas, Atención por chat, Atención telefónica, Captura en CRM, Escalamiento de casos, Redacción clara, Manejo de tiempos de respuesta, Encuestas de satisfacción, Inglés conversacional"),
    "Cocina": ("Cocinero con 3 años en línea caliente. Saco servicio de 120 platillos y cuido mermas e higiene. Busco un puesto en un restaurante con menú propio.",
        "Mise en place, Línea caliente, Manejo higiénico de alimentos, Control de mermas, Recetas estandarizadas, PEPS, Costeo de platillos, Corte de carnes, Inventario de cocina, Trabajo en servicio"),
    "Meseros y barra": ("Mesera con experiencia en restaurantes de alto movimiento. Atiendo ocho mesas, sugiero platillos y cuadro mi caja. Busco turno fijo.",
        "Toma de comandas, Venta sugerida, Cobro y corte de caja, Montaje de mesas, Servicio de bebidas, Preparación de café, Manejo de alérgenos, Punto de venta, Atención a grupos, Cierre de turno"),
    "Almacén y logística": ("Almacenista con manejo de 1,500 productos. Recibo, acomodo y surto con control de entradas y salidas. Busco un puesto en un centro de distribución.",
        "Control de inventarios, Recepción de mercancía, Surtido de pedidos, Montacargas, PEPS, Lectura de códigos, Conteos cíclicos, Excel, SAP, Embarques"),
    "Choferes y reparto": ("Chofer repartidor con licencia vigente y conocimiento de rutas urbanas. Entrego a tiempo, cuido la unidad y cobro sin diferencias. Busco ruta local.",
        "Manejo a la defensiva, Planeación de rutas, GPS, Revisión de la unidad, Cobro a clientes, Bitácora de viaje, Carga y descarga, Evidencia de entrega, Mecánica básica, Trato con clientes"),
    "Enfermería": ("Enfermera general con experiencia en hospitalización. Cuido los registros y explico con calma a pacientes y familias. Busco un puesto en hospital o clínica.",
        "Toma de signos vitales, Administración de medicamentos, Canalización, Curación de heridas, Registros clínicos, Control de infecciones, RCP básico, Triage, Cuidado del adulto mayor, Trato a familiares"),
    "Docencia": ("Docente de secundaria que planea clases con proyectos y evalúa con rúbricas. Mantengo comunicación con las familias. Busco un puesto de tiempo completo.",
        "Planeación didáctica, Rúbricas de evaluación, Manejo de grupo, Google Classroom, Adaptación de materiales, Aprendizaje por proyectos, Tutoría, Comunicación con familias, Presentaciones, Inclusión educativa"),
    "Diseño gráfico": ("Diseñador de marca y redes. Entrego archivos ordenados y explico cada decisión. Busco un puesto en agencia o equipo interno.",
        "Illustrator, Photoshop, Figma, Canva, Identidad de marca, Diseño editorial, Preparación para imprenta, Composición tipográfica, Edición de video, Presentación de propuestas"),
    "Marketing digital": ("Responsable de contenido para tres marcas locales. Planeo, publico y mido. Busco un puesto donde pueda probar campañas y aprender de los datos.",
        "Calendario editorial, Meta Ads, Google Analytics, SEO, Redacción publicitaria, Canva, Email marketing, Reporte de resultados, Atención en redes, Edición de video corto"),
    "Recursos humanos": ("Generalista con experiencia en reclutamiento operativo y expedientes. Doy respuesta a cada candidato. Busco un puesto en una empresa en crecimiento.",
        "Reclutamiento, Entrevista por competencias, Altas y bajas en el IMSS, Nómina, Expedientes laborales, Inducción, Ley Federal del Trabajo, Clima laboral, Descripción de puestos, Excel"),
}
OFICIOS = {nombre: {"perfil": perfil, "habilidades": lista.split(", ")} for nombre, (perfil, lista) in OFICIOS.items()}

_LUGAR = ("lugar", "Ciudad y fecha", "Puebla, 7 de diciembre de 2026")
_NOMBRE = ("nombre", "Tu nombre completo", "")
_JEFE = ("destinatario", "Para quién es (nombre y cargo)", "Lic. Laura Díaz, Recursos Humanos")
_EMPRESA = ("empresa", "Empresa", "")
_PUESTO = ("puesto", "Tu puesto", "")

DOCUMENTOS_LABORALES = {
    "carta-de-presentacion": {
        "titulo": "Carta de presentación", "descripcion": "Para acompañar tu CV en una vacante.",
        "nota": "Adáptala a cada vacante. La guía de carta de presentación tiene ejemplos.",
        "campos": [_LUGAR, _JEFE, ("puesto", "Puesto que buscas", ""), _EMPRESA,
                   ("prueba", "Una experiencia que demuestre que puedes", "atendí cuatro líneas de producción y reduje los paros"),
                   ("motivo", "Qué te interesa de la empresa", "su programa de capacitación"), ("contacto", "Teléfono y correo", ""), _NOMBRE],
        "texto": ["{lugar}", "{destinatario}", "Me interesa el puesto de {puesto} en {empresa}.", "En mi experiencia más reciente, {prueba}. Es el tipo de trabajo que describe su vacante y puedo hacerlo desde el primer día.",
                  "Me atrae de {empresa} {motivo}. Me gustaría platicar sobre cómo puedo ayudar a su equipo.", "Quedo a sus órdenes en {contacto}.", "Atentamente,", "{nombre}"],
    },
    "carta-de-renuncia": {
        "titulo": "Carta de renuncia", "descripcion": "Para avisar que dejas tu trabajo por decisión propia.",
        "nota": "Entrégala solo si de verdad quieres renunciar. Guarda una copia con fecha y firma de recibido, y no firmes hojas en blanco. Si te presionan para firmar, en México puedes pedir asesoría gratuita a la PROFEDET antes de hacerlo.",
        "campos": [_LUGAR, _JEFE, _EMPRESA, _PUESTO, ("ultimo", "Tu último día de trabajo", "21 de diciembre de 2026"), _NOMBRE],
        "texto": ["{lugar}", "{destinatario}", "{empresa}", "Por este medio informo mi decisión voluntaria de renunciar al puesto de {puesto}. Mi último día de trabajo será el {ultimo}.",
                  "Hasta esa fecha entregaré mis pendientes y apoyaré en el cambio. Solicito que se prepare el pago de las prestaciones que me corresponden.", "Agradezco la oportunidad de haber trabajado aquí.", "Atentamente,", "{nombre}", "Recibí (nombre, firma y fecha): ______________________"],
    },
    "carta-de-recomendacion": {
        "titulo": "Carta de recomendación", "descripcion": "Borrador para que lo revise y firme quien te recomienda.",
        "nota": "Solo vale si la revisa y la firma la persona que te recomienda. Envíale el borrador y deja que cambie lo que quiera.",
        "campos": [_LUGAR, ("nombre", "Nombre de la persona recomendada", ""), ("relacion", "De dónde se conocen", "trabajó conmigo en Taller Norte"), ("tiempo", "Cuánto tiempo", "dos años"),
                   ("ejemplo", "Algo concreto que hizo bien", "organizó el almacén y capacitó a dos compañeros"), ("firma", "Nombre y cargo de quien firma", ""), ("contacto", "Teléfono o correo de quien firma", "")],
        "texto": ["{lugar}", "A quien corresponda:", "Conozco a {nombre} porque {relacion} durante {tiempo}.", "En ese tiempo, {ejemplo}. Cumplió con lo que se le pidió y tuvo buen trato con el equipo.",
                  "Por eso recomiendo a {nombre}. Con gusto respondo cualquier duda en {contacto}.", "Atentamente,", "{firma}", "Firma: ______________________"],
    },
    "solicitud-de-constancia": {
        "titulo": "Solicitud de constancia de trabajo", "descripcion": "Para pedirle a tu empresa una constancia con puesto, antigüedad o sueldo.",
        "nota": "La constancia la emite y la firma tu empresa. Este documento solo la pide.",
        "campos": [_LUGAR, _JEFE, _PUESTO, ("ingreso", "Fecha en que entraste", "marzo de 2024"), ("datos", "Qué debe decir", "mi puesto, antigüedad y sueldo mensual"), ("motivo", "Para qué la necesitas", "un trámite bancario"), _NOMBRE],
        "texto": ["{lugar}", "{destinatario}", "Trabajo como {puesto} desde {ingreso}. Solicito una constancia de trabajo que incluya {datos}. La necesito para {motivo}.", "Agradezco que me indiquen cuándo puedo recogerla.", "Atentamente,", "{nombre}"],
    },
    "solicitud-de-permiso": {
        "titulo": "Solicitud de permiso", "descripcion": "Para faltar, salir antes o llegar tarde por un motivo concreto.",
        "nota": "No tienes que dar detalles médicos o familiares: «cita médica» o «asunto familiar» basta. Guarda la respuesta por escrito.",
        "campos": [_LUGAR, _JEFE, _PUESTO, ("fecha", "Día y horario", "el 15 de diciembre, de 9:00 a 13:00"), ("motivo", "Motivo general", "una cita médica"), ("cubre", "Cómo quedan tus pendientes", "mi compañera Ana cubrirá la recepción"), _NOMBRE],
        "texto": ["{lugar}", "{destinatario}", "Trabajo como {puesto}. Solicito permiso para ausentarme {fecha} por {motivo}.", "Para no afectar al equipo, {cubre}.", "Agradezco su respuesta por escrito.", "Atentamente,", "{nombre}", "Autoriza (nombre y firma): ______________________"],
    },
    "solicitud-de-vacaciones": {
        "titulo": "Solicitud de vacaciones", "descripcion": "Para pedir tus días con fechas claras.",
        "nota": "En México, después del primer año cumplido te corresponden al menos 12 días. Confirma cuántos tienes antes de pedirlos.",
        "campos": [_LUGAR, _JEFE, _PUESTO, ("dias", "Cuántos días", "6"), ("inicio", "Primer día", "21 de diciembre"), ("fin", "Último día", "28 de diciembre"), ("regreso", "Día en que regresas", "29 de diciembre"), _NOMBRE],
        "texto": ["{lugar}", "{destinatario}", "Solicito {dias} días de vacaciones, del {inicio} al {fin}. Regresaría a mi puesto de {puesto} el {regreso}.", "Antes de salir dejaré por escrito mis pendientes.", "Atentamente,", "{nombre}", "Autoriza (nombre y firma): ______________________"],
    },
}
