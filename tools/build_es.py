#!/usr/bin/env python3
"""Build es/index.html (Spanish) from index.html (English).

Run from the repo root after any change to index.html:

    python3 tools/build_es.py

The script fails loudly if an English string it expects is no longer in
index.html, and lists any visible English text that has no translation yet,
so the two pages cannot drift apart silently.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "es" / "index.html"

# ---------------------------------------------------------------- head / attributes
ATTRS = [
    ('<html lang="en">', '<html lang="es" data-base="../">'),
    ('<title>Smart Cents Solutions — Compliance · AI Integration · Back Office Operations</title>',
     '<title>Smart Cents Solutions — Cumplimiento · Integración de IA · Operaciones administrativas</title>'),
    ('content="Smart Cents Solutions is the fixer established businesses call for labor compliance exposure, broken back-office operations, and practical AI integration. Limited engagements."',
     'content="Smart Cents Solutions es la fixer a la que llaman las empresas establecidas ante una exposición de cumplimiento laboral, un área administrativa que dejó de funcionar o una integración práctica de IA. Contrataciones limitadas."'),
    ('<link rel="canonical" href="https://www.smartcentsconsulting.com/">',
     '<link rel="canonical" href="https://www.smartcentsconsulting.com/es/">'),
    ('content="Smart Cents Solutions — Don\'t call a consultant. Call a fixer."',
     'content="Smart Cents Solutions — No llame a un consultor. Llame a una fixer."'),
    ('content="Compliance · AI Integration · Back Office Operations. Limited engagements for established businesses."',
     'content="Cumplimiento · Integración de IA · Operaciones administrativas. Contrataciones limitadas para empresas establecidas."'),
    ('<meta property="og:url" content="https://www.smartcentsconsulting.com/">',
     '<meta property="og:url" content="https://www.smartcentsconsulting.com/es/">'),
    ('aria-label="Smart Cents Solutions, home"', 'aria-label="Smart Cents Solutions, inicio"'),
    ('aria-label="Primary"', 'aria-label="Principal"'),
    ('aria-label="Firm details"', 'aria-label="Datos de la firma"'),
    ('alt="Ms. MK Files. The woman behind the files. Maureen K. Poole."',
     'alt="Ms. MK Files. La mujer detrás de los expedientes. Maureen K. Poole."'),
    # language switcher: English page links to Spanish, Spanish page links back
    ('<a class="lang-top" href="es/" lang="es" hreflang="es"><span class="full">Español</span><span class="abbr" hidden aria-hidden="true">ES</span></a>',
     '<a class="lang-top" href="../" lang="en" hreflang="en"><span class="full">English</span><span class="abbr" hidden aria-hidden="true">EN</span></a>'),
    ('<a class="lang" href="es/" lang="es" hreflang="es">Español</a>',
     '<a class="lang" href="../" lang="en" hreflang="en">English</a>'),
]

# ---------------------------------------------------------------- blocks (contain inline tags)
BLOCKS = [
    ('Don’t call a consultant. Call a <em>fixer.</em>', 'No llame a un consultor. Llame a una <em>fixer.</em>'),
    ('If you’re here, you already know something needs <em>fixing.</em>', 'Si está aquí, ya sabe que hay algo que <em>arreglar.</em>'),
    ('Three things owners call us in to <em>fix.</em>', 'Tres cosas que los dueños nos llaman a <em>resolver.</em>'),
    ('You need a <em>fixer.</em> This is what one does.', 'Usted necesita una <em>fixer.</em> Esto es lo que hace.'),
    ('<h3><em>Diagnose</em></h3>', '<h3><em>Diagnosticar</em></h3>'),
    ('<h3><em>Contain</em></h3>', '<h3><em>Contener</em></h3>'),
    ('<h3><em>Rebuild</em></h3>', '<h3><em>Reconstruir</em></h3>'),
    ('<h3><em>Hand back</em></h3>', '<h3><em>Entregar</em></h3>'),
    ('Built and running. <em>Not</em> a sales pitch.', 'Construido y en operación. <em>No</em> es un discurso de ventas.'),
    ('8 <span>apps</span>', '8 <span>aplicaciones</span>'),
    ('<s>4 hrs</s> <b>20 min</b>', '<s>4 h</s> <b>20 min</b>'),
    ('<s>5–6 hrs</s> <b>20 min</b>', '<s>5–6 h</s> <b>20 min</b>'),
    ('<s>500</s> <b>40</b> <span>a day</span>', '<s>500</s> <b>40</b> <span>al día</span>'),
    ('What gets <em>built</em>', 'Qué se <em>construye</em>'),
    ('How it is <em>governed</em>', 'Cómo se <em>gobierna</em>'),
    ('What it is <em>built with</em>', 'Con qué se <em>construye</em>'),
    ('The proof is in the <em>results.</em>', 'La prueba está en los <em>resultados.</em>'),
    ('Weeks of preparation. Four days on site. <em>Zero penalty.</em>', 'Semanas de preparación. Cuatro días en sitio. <em>Cero multas.</em>'),
    ('A file that <em>ends</em> the conversation.', 'Un expediente que <em>cierra</em> la conversación.'),
    ('These are a few of them. <em>There are more.</em> The rest stay unnamed, because discretion is part of what was delivered.',
     'Estos son solo algunos. <em>Hay más.</em> El resto permanece sin nombre, porque la discreción es parte de lo que se entregó.'),
    ('The earlier the file is opened, the <em>more</em> there is to work with.', 'Cuanto antes se abre el expediente, <em>más</em> hay con qué trabajar.'),
    ('Maureen K. Poole, <em>on paper.</em>', 'Maureen K. Poole, <em>por escrito.</em>'),
    ('Four words we are <em>held</em> to.', 'Cuatro palabras que nos <em>obligan.</em>'),
    ('Asked <em>before</em> the first call.', 'Lo que se pregunta <em>antes</em> de la primera llamada.'),
    ('Tell us what is on the <em>table.</em>', 'Díganos qué hay sobre la <em>mesa.</em>'),
    ('Referring a <em>client?</em>', '¿Refiere a un <em>cliente?</em>'),
    ('Name <span>required</span>', 'Nombre <span>obligatorio</span>'),
    ('Email <span>required</span>', 'Correo electrónico <span>obligatorio</span>'),
    ('What is on the table? <span>required</span>', '¿Qué hay sobre la mesa? <span>obligatorio</span>'),
    ('Monday to Friday, 9:00 am to 4:00 pm Eastern.<br>Other times by appointment.',
     'Lunes a viernes, de 9:00 a. m. a 4:00 p. m., hora del Este.<br>Otros horarios con cita previa.'),
    # form topics: the value stays in English so inquiries arrive labeled consistently
    ('<option>A labor audit, notice, or investigation</option>', '<option value="A labor audit, notice, or investigation">Una auditoría, notificación o investigación laboral</option>'),
    ('<option>Classification, wage and hour, or prevailing wage</option>', '<option value="Classification, wage and hour, or prevailing wage">Clasificación, salarios y horas o salario prevaleciente</option>'),
    ('<option>A premium audit or tax audit</option>', '<option value="A premium audit or tax audit">Una auditoría de primas o de impuestos</option>'),
    ('<option>Back office operations</option>', '<option value="Back office operations">Operaciones administrativas</option>'),
    ('<option>AI integration</option>', '<option value="AI integration">Integración de IA</option>'),
    ('<option>I am referring a client</option>', '<option value="I am referring a client">Estoy refiriendo a un cliente</option>'),
    ('<option>Something else</option>', '<option value="Something else">Otro asunto</option>'),
    # the campaign posts are in English; say so on the Spanish page
    ('Reading the files costs nothing. It is where general questions get answered.',
     'Leer los expedientes no cuesta nada. Ahí se responden las preguntas generales. Las publicaciones están en inglés.'),
]

# ---------------------------------------------------------------- whole text nodes
TEXT = {
    'Skip to content': 'Saltar al contenido',
    'Menu': 'Menú',
    'What we fix': 'Qué resolvemos',
    'AI at work': 'IA en acción',
    'Record': 'Historial',
    'The record': 'El historial',
    'Résumé': 'Trayectoria',
    'FAQ': 'Preguntas',
    'Contact': 'Contacto',
    'Compliance · AI Integration · Back Office Operations': 'Cumplimiento · Integración de IA · Operaciones administrativas',
    'When the notice has arrived, the numbers do not tie, or the back office has stopped keeping up, you do not need someone else’s guess or opinion. You need the problem handled.':
        'Cuando ya llegó la notificación, los números no cuadran o el área administrativa dejó de dar abasto, usted no necesita la suposición ni la opinión de alguien más. Necesita que el problema se resuelva.',
    'Start a conversation': 'Iniciar una conversación',
    # hero illustration
    'OPEN FILE': 'EXPEDIENTE', 'MATTER': 'ASUNTO', 'CLIENT': 'CLIENTE', 'EXPOSURE': 'EXPOSICIÓN', 'STATUS': 'ESTADO',
    'Labor audit response': 'Auditoría laboral', 'Resolved': 'Resuelto', 'DEFENSIBLE': 'DEFENDIBLE',
    # facts strip
    'Principal': 'Directora',
    'Experience': 'Experiencia',
    'Twenty-plus years, hands on': 'Más de veinte años de trabajo directo',
    'Clients': 'Clientes',
    'Established businesses, typically $3M–$20M in revenue, and the attorneys who advise them':
        'Empresas establecidas, por lo general con ingresos de $3 a $20 millones, y los abogados que las asesoran',
    'How we work': 'Cómo trabajamos',
    'Remote consulting. On site only when the matter requires it.': 'Consultoría remota. Presencial solo cuando el asunto lo requiere.',
    'Engagements': 'Contrataciones',
    'A limited number at any one time': 'Un número limitado a la vez',
    # when
    'Let’s be honest': 'Seamos honestos',
    'Most owners find us through their attorney, their broker, or another owner who has been through it. It usually starts with one of these.':
        'La mayoría de los dueños llega a nosotros por su abogado, su corredor de seguros u otro dueño que ya pasó por esto. Suele empezar con una de estas situaciones.',
    'A Department of Labor notice, a subpoena, or an investigator at the door.':
        'Una notificación del Departamento de Trabajo, una citación o un investigador en la puerta.',
    'A classification, wage-and-hour, or prevailing wage question nobody inside can size.':
        'Una duda de clasificación, de salarios y horas o de salario prevaleciente que nadie en la empresa sabe dimensionar.',
    'An insurance premium audit or a sales and use tax assessment with a number that looks wrong.':
        'Una auditoría de primas de seguro o una determinación de impuesto sobre ventas y uso con una cifra que no parece correcta.',
    'A back office that grew slower than the company it is supposed to run.':
        'Un área administrativa que creció más despacio que la empresa que debe sostener.',
    'Spreadsheets and subscriptions doing the work a system should be doing.':
        'Hojas de cálculo y suscripciones haciendo el trabajo que debería hacer un sistema.',
    # fix
    'One firm, three disciplines. They are sold together because they fail together: a compliance problem is almost always an operations problem first.':
        'Una firma, tres disciplinas. Se ofrecen juntas porque fallan juntas: un problema de cumplimiento casi siempre es primero un problema de operaciones.',
    'Compliance': 'Cumplimiento',
    'Labor exposure, sized honestly and put in order. The goal is a file you can defend, built before anyone asks for it or rebuilt after they have.':
        'La exposición laboral, medida con honestidad y puesta en orden. La meta es un expediente que usted pueda defender, armado antes de que alguien lo pida o reconstruido después.',
    'Department of Labor audits and investigations': 'Auditorías e investigaciones del Departamento de Trabajo',
    'Worker classification, including New Jersey’s ABC test': 'Clasificación de trabajadores, incluida la prueba ABC de Nueva Jersey',
    'Prevailing wage and certified payroll': 'Salario prevaleciente y nómina certificada',
    'OCIP and CCIP wrap enrollment and reporting': 'Inscripción y reportes en programas de seguro OCIP y CCIP',
    'Subcontractor compliance programs': 'Programas de cumplimiento para subcontratistas',
    'Premium audit and sales and use tax audit response': 'Respuesta a auditorías de primas y de impuesto sobre ventas y uso',
    'Operations': 'Operaciones',
    'The back office, taken apart and rebuilt so it reports the truth: payroll, records, job cost, and the processes that connect them.':
        'El área administrativa, desarmada y reconstruida para que diga la verdad: nómina, registros, costos por obra y los procesos que los conectan.',
    'Payroll and records reconstruction': 'Reconstrucción de nómina y registros',
    'Accounting and job-cost systems that tie out': 'Sistemas de contabilidad y de costos por obra que cuadran',
    'Document control and retention': 'Control y conservación de documentos',
    'Process design across finance, HR, and administration': 'Diseño de procesos en finanzas, recursos humanos y administración',
    'Controller-level oversight while the fix is in progress': 'Supervisión a nivel de contraloría mientras se hace la corrección',
    'AI Integration': 'Integración de IA',
    'AI integration': 'Integración de IA',
    'AI put to work in the back office, not put on display. Built around how your people already operate, with your data handled like it matters.':
        'IA puesta a trabajar en el área administrativa, no en exhibición. Construida en torno a cómo ya trabaja su gente, y con sus datos tratados con el cuidado que merecen.',
    'Workflow review: where AI saves hours and where it adds risk': 'Revisión de flujos de trabajo: dónde la IA ahorra horas y dónde añade riesgo',
    'Internal tools that replace per-seat subscriptions': 'Herramientas internas que reemplazan suscripciones por usuario',
    'Automation of repetitive compliance and administrative work': 'Automatización de tareas repetitivas de cumplimiento y administración',
    'Document intake, classification, and retrieval': 'Recepción, clasificación y búsqueda de documentos',
    'Staff setup, guardrails, and data-handling rules': 'Preparación del personal, salvaguardas y reglas para el manejo de datos',
    # how
    'How an engagement runs': 'Cómo se lleva un asunto',
    'Quietly, in order, and in coordination with your attorney and your accountant. The work is done remotely, and on site only when the matter requires it. What is found stays with you and your counsel.':
        'Con discreción, en orden y en coordinación con su abogado y su contador. El trabajo se hace a distancia, y de forma presencial solo cuando el asunto lo requiere. Lo que se encuentra queda entre usted y su abogado.',
    'Read the records, not the summary. Establish what happened, what it exposes, and what the real number is.':
        'Leer los registros, no el resumen. Establecer qué pasó, qué expone y cuál es la cifra real.',
    'Stop the exposure from growing. Organize the file, set one point of contact, and answer what was actually asked.':
        'Evitar que la exposición crezca. Ordenar el expediente, fijar un solo punto de contacto y responder a lo que realmente se pidió.',
    'Correct the system that produced the problem, so the same facts do not produce it again next year.':
        'Corregir el sistema que produjo el problema, para que los mismos hechos no lo repitan el año siguiente.',
    'Leave your people running it, with documentation that stands on its own. A fix that needs us forever is not a fix.':
        'Dejar a su gente a cargo, con documentación que se sostiene sola. Una solución que nos necesita para siempre no es una solución.',
    # ai
    'Maureen was a systems engineer before she was a controller. The AI work is done by the same person who knows what the payroll, the job cost, and the audit file have to look like when it is finished.':
        'Maureen fue ingeniera de sistemas antes de ser contralora. El trabajo de IA lo hace la misma persona que sabe cómo deben quedar la nómina, los costos por obra y el expediente de auditoría al terminar.',
    'Internal software': 'Software interno',
    'Built and deployed inside Microsoft Teams for a specialty contractor, replacing flat project boards: scheduling, lookahead, fleet, equipment, change orders, and subcontractor compliance among them.':
        'Construidas e implementadas dentro de Microsoft Teams para un contratista especializado, en reemplazo de tableros de proyecto planos: programación, planificación a corto plazo, flota, equipo, órdenes de cambio y cumplimiento de subcontratistas, entre otras.',
    'Wrap enrollment calculation': 'Cálculo para OCIP y CCIP',
    'An OCIP and CCIP payroll and insurance-cost calculation, turned into a repeatable tool.':
        'Un cálculo de nómina y costo de seguro para OCIP y CCIP, convertido en una herramienta repetible.',
    'Cross-system review': 'Revisión entre sistemas',
    'GPS records checked against scheduling and payroll through one question to an assistant connected to the company’s own data.':
        'Registros de GPS cotejados con la programación y la nómina mediante una sola pregunta a un asistente conectado a los datos de la propia empresa.',
    'Inbox triage': 'Clasificación del correo',
    'Mail, chat, and sent items scanned and sorted so that only what needs a decision reaches a person.':
        'Correo, chat y mensajes enviados revisados y ordenados para que a una persona solo le llegue lo que requiere una decisión.',
    'Internal applications on Microsoft 365 and Azure, deployed where staff already work': 'Aplicaciones internas en Microsoft 365 y Azure, implementadas donde el personal ya trabaja',
    'Assistants connected to company records, with access limited by role': 'Asistentes conectados a los registros de la empresa, con acceso limitado según el puesto',
    'Repeatable tools for calculations, forms, and audit packages': 'Herramientas repetibles para cálculos, formularios y paquetes de auditoría',
    'Accounting-system integration, including QuickBooks Desktop': 'Integración con sistemas contables, incluido QuickBooks Desktop',
    'Company data stays in the company’s own tenant and accounts': 'Los datos de la empresa permanecen en el entorno y las cuentas de la propia empresa',
    'The company owns the code, the repositories, and the access': 'La empresa es dueña del código, los repositorios y los accesos',
    'One tool at a time: build, test, deploy, then the next': 'Una herramienta a la vez: construir, probar, implementar y luego la siguiente',
    'Staff are trained to run and extend it without us': 'El personal queda capacitado para operarlo y ampliarlo sin nosotros',
    'Claude, ChatGPT, and Gemini, chosen by task': 'Claude, ChatGPT y Gemini, elegidos según la tarea',
    'Multi-agent orchestration for recurring work': 'Orquestación de múltiples agentes para el trabajo recurrente',
    'Microsoft 365, Teams, Azure, and GitHub': 'Microsoft 365, Teams, Azure y GitHub',
    'A compliance platform of our own, in development': 'Una plataforma de cumplimiento propia, en desarrollo',
    # record
    'A selection, not the full list. Names stay out of print, and the numbers are from closed matters.':
        'Una selección, no la lista completa. Los nombres no se publican, y las cifras corresponden a asuntos cerrados.',
    'Federal labor investigation': 'Investigación laboral federal',
    'Initial assessment against final. Two years of documentation and proof of corrective action were already in the file.':
        'Determinación inicial frente a la final. El expediente ya contenía dos años de documentación y prueba de las medidas correctivas.',
    'State sales and use tax audit': 'Auditoría estatal de impuesto sobre ventas y uso',
    'Approximate initial assessment against final, penalties included.': 'Determinación inicial aproximada frente a la final, con multas incluidas.',
    'Second sales and use tax audit': 'Segunda auditoría de impuesto sobre ventas y uso',
    'Exposure across a four-year audit window against the final figure for all four years.':
        'Exposición en un periodo de auditoría de cuatro años frente a la cifra final por los cuatro años.',
    'Results from past engagements, with client details withheld. Every matter turns on its own facts and records. No outcome is promised or implied.':
        'Resultados de contrataciones anteriores, sin datos de los clientes. Cada asunto depende de sus propios hechos y registros. No se promete ni se da a entender ningún resultado.',
    'A federal wage-and-hour audit at a growing contractor. The file was prepared for weeks before the Department of Labor arrived. They were on site for four days, working open-book with one point of contact, and it closed with a warning and no penalty.':
        'Una auditoría federal de salarios y horas a un contratista en crecimiento. El expediente se preparó durante semanas antes de que llegara el Departamento de Trabajo. Estuvieron cuatro días en sitio, trabajando a libro abierto con un solo punto de contacto, y el caso se cerró con una advertencia y sin multa.',
    'At the same contractor, a compliance program built after the first investigation was revised after the second. The third was dropped.':
        'En el mismo contratista, un programa de cumplimiento creado tras la primera investigación se revisó después de la segunda. La tercera se retiró.',
    'If one of these looks like your week': 'Si alguna de estas situaciones se parece a su semana',
    'Send a message': 'Enviar un mensaje',
    # principal
    'The principal': 'La directora',
    'Principal, Smart Cents Solutions': 'Directora, Smart Cents Solutions',
    'Twenty-five years as a business operator, I know better than most what it takes to run a business in a world that’s overregulated, misinformed, and changing faster than anyone can keep up. It’s a nightmare. I’ve lived it.':
        'Con veinticinco años como operadora de negocios, sé mejor que la mayoría lo que cuesta dirigir una empresa en un mundo sobrerregulado, mal informado y que cambia más rápido de lo que nadie puede seguir. Es una pesadilla. Yo la he vivido.',
    'I’m old school. I look you in the eye, shake your hand, and my word is my bond. Relationships mean something, and honesty isn’t optional, for me or for anyone I work with.':
        'Soy de la vieja escuela. Miro a los ojos, doy la mano y mi palabra vale. Las relaciones significan algo, y la honestidad no es opcional, ni para mí ni para nadie con quien trabajo.',
    'Twenty-plus years of walking into broken systems, finding what is actually wrong, and rebuilding them so they hold.':
        'Más de veinte años de entrar a sistemas que no funcionan, encontrar lo que realmente falla y reconstruirlos para que se sostengan.',
    'I started in enterprise technology as a Tier III technical analyst at AT&amp;T. In 2003 I founded Just In Time Resources, my first step into construction. In 2004 I joined a drywall contractor, where I spent nine years running finance, human resources, and IT while it grew from $6 million to $32 million in revenue. I founded Smart Cents Solutions in 2013.':
        'Comencé en tecnología empresarial como analista técnica de nivel III en AT&amp;T. En 2003 fundé Just In Time Resources, mi primer paso en la construcción. En 2004 me incorporé a un contratista de paneles de yeso (drywall), donde dirigí durante nueve años finanzas, recursos humanos y TI mientras la empresa crecía de $6 millones a $32 millones en ingresos. Fundé Smart Cents Solutions en 2013.',
    'That sequence is what clients hire. The compliance work comes from two decades of sitting across the table from investigators and auditors. The operations work comes from running the back office of a company while it quintupled. The AI work comes from being a technologist before I was either.':
        'Esa trayectoria es lo que los clientes contratan. El trabajo de cumplimiento viene de dos décadas de sentarme frente a investigadores y auditores. El trabajo de operaciones viene de dirigir el área administrativa de una empresa mientras se quintuplicaba. El trabajo de IA viene de haber sido tecnóloga antes que cualquiera de las dos cosas.',
    'Twenty-plus years in construction finance, operations, and compliance': 'Más de veinte años en finanzas, operaciones y cumplimiento en la construcción',
    'Works with': 'Trabaja con',
    'Owners, and the attorneys, accountants, and brokers who advise them': 'Dueños de empresas, y los abogados, contadores y corredores que los asesoran',
    'Remote consulting, with on-site work only when needed': 'Consultoría remota, con trabajo presencial solo cuando hace falta',
    'Offices': 'Oficinas',
    'Middletown, NJ and Spring, TX (The Woodlands)': 'Middletown, NJ y Spring, TX (The Woodlands)',
    # resume
    'Technology first, then construction finance and operations, then compliance. Employers and clients are described, not named.':
        'Primero tecnología, luego finanzas y operaciones en la construcción, después cumplimiento. Los empleadores y clientes se describen, no se nombran.',
    '2013 – present': '2013 – presente',
    'Founder and Principal': 'Fundadora y directora',
    'Compliance, operations, and AI integration for established businesses. Labor audit and investigation response, worker classification, prevailing wage and certified payroll, wrap insurance programs, premium and tax audit response, and back-office rebuilds. Designs and builds internal applications and AI tooling inside the companies she works with.':
        'Cumplimiento, operaciones e integración de IA para empresas establecidas. Respuesta a auditorías e investigaciones laborales, clasificación de trabajadores, salario prevaleciente y nómina certificada, programas de seguro consolidado (wrap), respuesta a auditorías de primas y de impuestos, y reconstrucción de áreas administrativas. Diseña y construye aplicaciones internas y herramientas de IA dentro de las empresas con las que trabaja.',
    'Director of Finance, Human Resources and IT': 'Directora de Finanzas, Recursos Humanos y TI',
    'Multi-trade drywall and insulation subcontractor': 'Subcontratista de varios oficios: paneles de yeso y aislamiento',
    'Ran the back office while revenue grew from about $6 million to $32 million with a combined workforce of more than 200. Primary liaison on labor audits and investigations, and author of the compliance program that followed.':
        'Dirigió el área administrativa mientras los ingresos crecían de unos $6 millones a $32 millones, con una fuerza laboral combinada de más de 200 personas. Enlace principal en auditorías e investigaciones laborales, y autora del programa de cumplimiento que les siguió.',
    'Key Person, manufacturing start-up': 'Persona clave en una empresa manufacturera nueva',
    'Architectural glass manufacturer · concurrent': 'Fabricante de vidrio arquitectónico · en paralelo',
    'Start-up operations, systems, and plant certification for a new manufacturing company.':
        'Operaciones de arranque, sistemas y certificación de planta para una nueva empresa manufacturera.',
    'Founder': 'Fundadora',
    'IT and accounting support for small businesses, and her first step into the construction industry.':
        'Soporte de TI y contabilidad para pequeñas empresas, y su primer paso en la industria de la construcción.',
    'Tier III Technical Analyst': 'Analista técnica de nivel III',
    'Enterprise messaging and server support for more than 100,000 users, including the migration from Exchange 5.5 to Exchange 2000.':
        'Soporte de mensajería y servidores empresariales para más de 100,000 usuarios, incluida la migración de Exchange 5.5 a Exchange 2000.',
    'Installation Team Manager': 'Gerente del equipo de instalación',
    'Point-of-sale systems · New York, New Jersey, Pennsylvania, Delaware': 'Sistemas de punto de venta · Nueva York, Nueva Jersey, Pensilvania, Delaware',
    'Installed, networked, and programmed restaurant point-of-sale systems, then managed the installation team.':
        'Instaló, conectó en red y programó sistemas de punto de venta para restaurantes, y después dirigió al equipo de instalación.',
    'Credentials': 'Credenciales',
    'IRS Annual Filing Season Program participant': 'Participante del Annual Filing Season Program del IRS',
    'IRS-registered Electronic Return Originator': 'Electronic Return Originator registrada ante el IRS',
    'Microsoft MCSE, MCSA, MCP (legacy)': 'Microsoft MCSE, MCSA, MCP (anteriores)',
    'Compliance and finance': 'Cumplimiento y finanzas',
    'Wage and hour, classification, prevailing wage': 'Salarios y horas, clasificación, salario prevaleciente',
    'Certified payroll and wrap insurance programs': 'Nómina certificada y programas de seguro consolidado (wrap)',
    'Commercial insurance and premium audits': 'Seguros comerciales y auditorías de primas',
    'Sales and use tax audit response': 'Respuesta a auditorías de impuesto sobre ventas y uso',
    'Technology': 'Tecnología',
    'AI platforms: Claude, ChatGPT, Gemini': 'Plataformas de IA: Claude, ChatGPT, Gemini',
    'Agent orchestration and internal app development': 'Orquestación de agentes y desarrollo de aplicaciones internas',
    'QuickBooks Desktop Enterprise and integrations': 'QuickBooks Desktop Enterprise e integraciones',
    # standards
    'Standards': 'Principios',
    'They decide which engagements are accepted and how every one of them is run.': 'Deciden qué contrataciones se aceptan y cómo se lleva cada una.',
    'Intelligence': 'Inteligencia',
    'Know the rule, know the record, and know the person across the table. All three, before anything is said.':
        'Conocer la regla, conocer el registro y conocer a la persona al otro lado de la mesa. Las tres cosas, antes de decir nada.',
    'Integrity': 'Integridad',
    'Open book. What the records show is what gets presented. Money is a tool, and it is handled like one.':
        'Libro abierto. Se presenta lo que muestran los registros. El dinero es una herramienta, y se maneja como tal.',
    'Efficiency': 'Eficiencia',
    'Do it right once. Your time, your counsel’s time, and the investigator’s time all cost you money.':
        'Hacerlo bien una sola vez. Su tiempo, el de su abogado y el del investigador le cuestan dinero.',
    'Twenty-plus years inside the companies that were being examined. Pattern recognition is not learned from a statute.':
        'Más de veinte años dentro de las empresas que estaban siendo examinadas. Reconocer patrones no se aprende leyendo una ley.',
    # mk files
    'From the firm · Published regularly': 'De la firma · Publicación periódica',
    'Ms. MK is Maureen K. Poole, the woman behind the files.': 'Ms. MK es Maureen K. Poole, la mujer detrás de los expedientes.',
    'Ms. MK opens one file at a time: a rule, an enforcement practice, or an employer right that most owners were never told about. Short, plain, and public.':
        'Ms. MK abre un expediente a la vez: una regla, una práctica de fiscalización o un derecho del empleador que a la mayoría de los dueños nunca les explicaron. Breve, claro y público.',
    'Read the files': 'Lea los expedientes',
    'The MK Files are education and information only. They are not legal advice, and reading them does not create a client relationship.':
        'The MK Files son solo educación e información. No constituyen asesoría legal, y leerlos no crea una relación con el cliente.',
    'Files': 'Expedientes',
    'Every file is posted on the channels listed here.': 'Todos los expedientes están publicados en los canales que aparecen aquí.',
    'Open any one to read them all, from the first file to the newest.': 'Abra cualquiera para leerlos todos, desde el primero hasta el más reciente.',
    # faq
    'Questions': 'Preguntas',
    'What is a fixer?': '¿Qué es una fixer?',
    'The person you call when the problem is already on the table. A consultant studies the situation and recommends. A fixer goes into the records, deals with the people involved, corrects the system that caused it, and hands it back working.':
        'La persona a la que usted llama cuando el problema ya está sobre la mesa. Un consultor estudia la situación y recomienda. Una fixer entra a los registros, trata con las personas involucradas, corrige el sistema que lo causó y lo devuelve funcionando.',
    'Why only a limited number of engagements?': '¿Por qué solo un número limitado de contrataciones?',
    'Because the work is done by the principal, not delegated, and because not every engagement is one we will take. We look for alignment on ethics before alignment on scope. We do not accept engagements designed to exploit the law or the people working under it. That line is non-negotiable.':
        'Porque el trabajo lo hace la directora, sin delegarlo, y porque no aceptamos cualquier contratación. Buscamos coincidir en ética antes que en alcance. No aceptamos contrataciones diseñadas para aprovecharse de la ley o de las personas que trabajan bajo ella. Ese límite no es negociable.',
    'Defensible, not perfect.': 'Defendible, no perfecto.',
    'That’s the standard. We understand business, and things happen. If you’re looking to hide, lie, or game the system, keep looking. If you’re looking to be better and fly straighter, you’re in the right place.':
        'Ese es el estándar. Entendemos los negocios, y las cosas pasan. Si lo que busca es ocultar, mentir o burlar el sistema, siga buscando. Si lo que busca es ser mejor y andar más derecho, está en el lugar correcto.',
    'Is this legal advice?': '¿Es esto asesoría legal?',
    'No. Smart Cents Solutions is not a law firm and does not give legal advice or represent anyone before a court. We handle records, systems, and operations, and we work alongside your attorney. Where privilege matters, we are engaged through counsel.':
        'No. Smart Cents Solutions no es un bufete de abogados y no da asesoría legal ni representa a nadie ante un tribunal. Nos encargamos de registros, sistemas y operaciones, y trabajamos junto a su abogado. Cuando el privilegio abogado-cliente importa, nos contrata el abogado.',
    'Do you replace my bookkeeper or CPA?': '¿Reemplazan a mi tenedor de libros o a mi contador público (CPA)?',
    'We do not replace your bookkeeper or CPA. We are the operations and compliance backstop that makes their work cleaner and your back office more defensible.':
        'No reemplazamos a su tenedor de libros ni a su contador público. Somos el respaldo de operaciones y cumplimiento que hace más limpio el trabajo de ellos y más defendible su área administrativa.',
    'Do you still offer payroll, bookkeeping, and tax preparation?': '¿Todavía ofrecen nómina, teneduría de libros y preparación de impuestos?',
    'Not as standing services. Twenty-plus years of doing that work is the reason the fixes hold, and it is applied inside engagements where a payroll, a set of books, or a filing history has to be reconstructed.':
        'No como servicios permanentes. Más de veinte años de hacer ese trabajo son la razón por la que las soluciones se sostienen, y se aplican dentro de contrataciones en las que hay que reconstruir una nómina, unos libros contables o un historial de declaraciones.',
    'Can I book a call to ask a few questions?': '¿Puedo agendar una llamada para hacer unas preguntas?',
    'Engagements are scoped and paid. General questions are answered in public through The MK Files, at no cost. If you have a specific matter, send a message through the contact form and tell us who referred you.':
        'Las contrataciones tienen un alcance definido y son pagadas. Las preguntas generales se responden en público a través de The MK Files, sin costo. Si tiene un asunto específico, envíe un mensaje por el formulario de contacto y díganos quién lo refirió.',
    # contact
    'Inquiries are confidential. Put the facts in writing and you will get a direct answer, including when we are not the right call.':
        'Las consultas son confidenciales. Ponga los hechos por escrito y recibirá una respuesta directa, incluso cuando no seamos la opción adecuada.',
    'Company': 'Empresa',
    'Phone': 'Teléfono',
    'What is this about?': '¿De qué se trata?',
    'Referred by': 'Referido por',
    'Leave this empty': 'Deje esto vacío',
    'Send message': 'Enviar mensaje',
    'Do not include Social Security numbers or other sensitive records in this form.': 'No incluya números de Seguro Social ni otros datos sensibles en este formulario.',
    'Email': 'Correo electrónico',
    'Remote consulting. On site only when needed.': 'Consultoría remota. Presencial solo cuando hace falta.',
    'Hours': 'Horario',
    'Attorneys, accountants, brokers': 'Abogados, contadores, corredores',
    'Send the matter in two lines and choose “I am referring a client.” We coordinate with you first, and with your client only on your say.':
        'Envíe el asunto en dos líneas y elija «Estoy refiriendo a un cliente». Coordinamos primero con usted, y con su cliente solo cuando usted lo indique.',
    'Follow': 'Síganos',
    # footer
    'The firm': 'La firma',
    'Smart Cents Consulting LLC dba Smart Cents Solutions. All rights reserved.': 'Smart Cents Consulting LLC dba Smart Cents Solutions. Todos los derechos reservados.',
    'Smart Cents Solutions is not a law firm or a certified public accounting firm. Nothing on this site is legal, tax, or accounting advice, and nothing here creates a client relationship. Past results describe specific matters and do not predict future outcomes.':
        'Smart Cents Solutions no es un bufete de abogados ni una firma de contadores públicos certificados. Nada en este sitio constituye asesoría legal, fiscal o contable, y nada aquí crea una relación con el cliente. Los resultados anteriores describen asuntos específicos y no predicen resultados futuros.',
}

# Text that is intentionally the same in both languages (names, brands, figures).
SAME = {
    'Smart Cents', 'Solutions', 'fixer.', 'Maureen K. Poole', 'Maureen K.', 'Poole', 'The MK Files', 'The', 'MK', 'Files',
    'Let’s open the files.', 'Smart Cents Consulting LLC dba Smart Cents Solutions', 'Just In Time Resources LLC',
    'AT&amp;T', 'Intuit Certified ProAdvisor', 'Microsoft 365, Teams, Azure, GitHub', 'Middletown, NJ',
    'Spring, TX (The Woodlands)', 'SCSWebInfo@smartcentsconsulting.com', 'English', '©',
}


def text_nodes(html):
    body = html[html.index('<body'):]
    body = re.sub(r'<script.*?</script>', '', body, flags=re.S)
    return [t.strip() for t in re.findall(r'>([^<>]+)<', body) if t.strip()]


def main():
    html = SRC.read_text(encoding='utf-8')
    problems = []

    for en, es in ATTRS + BLOCKS:
        if en not in html:
            problems.append('missing in index.html: ' + en[:90])
        html = html.replace(en, es)

    def swap(m):
        key = m.group(2)
        return '>' + m.group(1) + TEXT.get(key, key) + m.group(3) + '<'
    used = set()

    def swap_track(m):
        if m.group(2) in TEXT:
            used.add(m.group(2))
        return swap(m)
    html = re.sub(r'>(\s*)([^<>]*?[^<>\s][^<>]*?|[^<>\s])(\s*)<', swap_track, html)

    for en in TEXT:
        if en not in used:
            problems.append('translation no longer used (English text changed?): ' + en[:90])

    # relative paths now sit one folder up
    html = re.sub(r'(href|src)="(assets/|favicon\.svg)', r'\1="../\2', html)

    # anything visible that is still English and not on the allow list
    es_values = set(TEXT.values())
    for t in text_nodes(html):
        if t in SAME or t in es_values:
            continue
        if re.fullmatch(r'[\d\s$.,·–\-+%:()a-zA-Z]{0,14}', t) and not re.search(r'[A-Za-z]{4,}', t):
            continue  # numbers, years, short figures
        if t in TEXT:
            problems.append('still English on the Spanish page: ' + t[:90])

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding='utf-8')
    print('wrote', OUT.relative_to(ROOT), len(html), 'bytes')
    if problems:
        print('\n'.join('PROBLEM: ' + p for p in problems))
        sys.exit(1)


if __name__ == '__main__':
    main()
