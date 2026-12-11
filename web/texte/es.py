# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: CC-BY-4.0
# Textos en español. Las cifras son marcadores [[...]] que build.py rellena desde el repositorio.
L = {
    "code": "es", "hreflang": "es", "locale": "es_ES", "name": "Español", "short": "es",
    "slugs": {"how": "como-funciona", "verify": "verificar-credencial",
              "oversight": "supervision-humana-ia-reglamento",
              "trailer": "declarar-uso-de-ia-en-commits", "faq": "preguntas-frecuentes"},
    "nav": {"home": "Inicio", "how": "Cómo funciona", "verify": "Verificar una credencial",
            "oversight": "Supervisión humana", "trailer": "Assisted-by en commits", "faq": "Preguntas frecuentes"},
    "root_desc": "Prueba de código abierto de la supervisión humana en sesiones con agentes de IA. Elige tu idioma.",
    "feature_list": [
        "Registros de sesión firmados, solo con recuentos, tiempos y hashes",
        "Credenciales Open Badges 3.0 sobre muchas sesiones",
        "Credencial de supervisión derivada con reglas públicas",
        "Página de verificación sin red y verificador de línea de comandos",
        "Trailer Assisted-by para commits",
        "Corpus de conformidad y especificación en inglés",
    ],
    "ui": {
        "skip": "Saltar al contenido", "nav_label": "Principal", "lang_label": "Idioma",
        "footer_label": "Pie de página",
        "code": "Código fuente en GitHub", "imprint": "Aviso legal", "privacy": "Privacidad",
        "licence": "Código: Apache-2.0. Especificación, esquema, reglas y corpus: CC BY 4.0.",
        "product": "Un producto de irot",
        "not_cert": "Steerbook no es una certificación ni una prueba conforme al Reglamento de IA.",
        "facts": {"metrics": "métricas", "cases": "casos de conformidad", "tests": "funciones de prueba",
                  "commands": "comandos", "levels": "niveles"},
        "rec": {"caption": "Tres registros de sesión de ejemplo del repositorio (sesiones sintéticas, clave desechable)",
                "record": "Registro", "prompts": "Encargos", "interruptions": "Interrumpidos",
                "rejections": "Rechazados", "corrections": "Correcciones", "tool_calls": "Llamadas a herramientas",
                "tests": "Pruebas ok / ejecutadas"},
        "cred": {"caption": "Credencial Steerbook sobre estos tres registros (archivo de ejemplo real)",
                 "metric": "Métrica", "value": "Valor"},
        "supcred": {"caption": "Credencial de supervisión sobre {n} sesiones inventadas que alcanzan justo el nivel 1 (archivo de ejemplo real)",
                    "metric": "Medida", "value": "Valor"},
        "levels": {"caption": "Valores mínimos por nivel (reglas aufsicht-v0.1, umbrales en borrador)",
                   "measure": "Medida", "level": "Nivel"},
        "cmds": {"caption": "La herramienta de línea de comandos", "cmd": "Comando", "what": "Para qué sirve"},
    },
    "metrics": {
        "sitzungen": "Sesiones", "aktive_stunden": "Horas activas", "auftraege": "Encargos de la persona",
        "eingriffe": "Intervenciones a mitad de turno", "unterbrechungen": "Interrupciones",
        "ablehnungen": "Llamadas a herramientas rechazadas", "korrekturen": "Correcciones",
        "uebernahmen": "Tomas de control (propuesta cambiada antes de aceptarla)",
        "werkzeugaufrufe": "Llamadas a herramientas del agente", "testlaeufe": "Ejecuciones de pruebas",
        "commits": "Commits", "korrekturquote": "Tasa de corrección", "ablehnungsquote": "Tasa de rechazo",
        "eingriffe_je_stunde": "Intervenciones por hora activa", "werkzeuge": "Herramientas de agente distintas",
        "modelle": "Modelos distintos",
    },
    "sup_metrics": {
        "stufe": "Nivel alcanzado", "sitzungen": "Sesiones", "tage": "Días distintos con una sesión",
        "aktive_stunden": "Horas activas", "auftraege": "Encargos de la persona",
        "eingriffe": "Intervenciones, rechazos y tomas de control", "eingriffsquote": "Tasa de intervención",
        "modelle": "Modelos distintos",
    },
    "commands": {
        "extract": "Registro de sesión a partir de un log de Claude Code",
        "pruefstand-adapter": "Sistema bajo prueba para el ejecutor de Conformbench (corpus de conformidad)",
        "hook-sessionend": "Hook para el evento SessionEnd de Claude Code (no se instala solo)",
        "abarbeiten": "Convertir la cola en registros de sesión firmados",
        "hook-install": "Añadir el hook a los ajustes de Claude Code (muestra antes lo que haría; escribe solo con --apply)",
        "hook-remove": "Quitar solo este hook de los ajustes de Claude Code (muestra antes; escribe solo con --apply)",
        "status": "Resumen de solo lectura: wallet, registros, cola, errores; ¿llegan sesiones?",
        "wallet": "Crear o mostrar la wallet (did:jwk)",
        "ausstellen": "Emitir la credencial Steerbook",
        "aufsicht": "Derivar la credencial de supervisión con las reglas públicas, o decir qué falta",
        "trailer": "Trailer Assisted-by y párrafo de changelog para un commit",
        "commit-trailer": "El propio hook de git: añade Assisted-by de la última sesión de esta carpeta al mensaje del commit (nunca bloquea un commit)",
        "git-hook-install": "Configurar un hook de git que añade el trailer Assisted-by a cada commit (muestra antes; escribe solo con --apply)",
        "git-hook-remove": "Quitar solo ese hook de git (muestra antes; escribe solo con --apply)",
        "struktur": "Comprobar la deriva del formato del log (solo recuentos; código 1 si hay deriva)",
        "widerrufen": "Marcar una entrada de estado como revocada",
        "statusliste": "Escribir la lista de revocación (W3C Bitstring Status List)",
        "pruefen": "Verificar una credencial; si se quiere, recontar desde registros y logs",
        "pruefseite": "Escribir la página de verificación (un archivo HTML, sin red)",
    },
    "pages": {},
    "faq": [],
}

P = L["pages"]

P["home"] = {
    "title": "Steerbook: prueba de supervisión humana de agentes de IA",
    "desc": "Steerbook, de código abierto, cuenta en el log de tus agentes de IA lo que decidiste, detuviste y rechazaste. Registros firmados y verificables sin red.",
    "kicker": "Código abierto · irot Steerbook",
    "h1": "Prueba de la supervisión humana en sesiones con agentes de IA",
    "lead": "irot Steerbook cuenta lo que decidiste, interrumpiste, rechazaste y corregiste en una sesión con un agente de IA. Lee el log del propio agente, conserva solo recuentos, tiempos y hashes, y los convierte en registros firmados y credenciales Open Badges que cualquiera puede verificar.",
    "body": """
<div class="cta"><a class="btn" href="[[link:how]]">Cómo funciona</a><a class="btn alt" href="[[ghroot]]">Código fuente en GitHub</a></div>
[[c:facts]]

<h2 id="problem">El problema</h2>
<p>Cada vez más proyectos de código abierto, empleadores y clientes piden que se diga cómo se usaron las herramientas de IA. «Lo revisé todo» se escribe en un segundo y es difícil de comprobar. Sin embargo, el log de sesión del agente ya anota, línea a línea, lo que escribiste, cuándo detuviste al agente y qué llamadas a herramientas rechazaste. Steerbook cuenta exactamente eso y nada más.</p>
<p>Así el <em>human in the loop</em>, la persona en el circuito de decisión, deja de ser una afirmación. Hoy Steerbook lee los logs de Claude Code. El formato es abierto para que otras herramientas añadan sus propios lectores.</p>

<h2 id="levels">Tres niveles, cada uno comprobable</h2>
<div class="cards">
<div class="card"><span class="n">1</span><h3>Registro de sesión</h3><p>Un pequeño archivo JSON por sesión (<code>[[schema_id]]</code>) con solo recuentos, tiempos y hashes: sin texto, sin rutas, sin nombres de archivo. Se crea en tu equipo, se firma con tu clave y se puede reproducir desde el log.</p></div>
<div class="card"><span class="n">2</span><h3>Credencial Steerbook</h3><p>Una credencial Open Badges 3.0 (VC-JWT, RS256) sobre muchos registros, con [[n_metrics]] métricas como encargos, interrupciones, llamadas rechazadas y correcciones.</p></div>
<div class="card"><span class="n">3</span><h3>Credencial de supervisión</h3><p>El mismo formato, derivado con <a href="[[link:oversight]]#levels">reglas públicas</a>. Sin examen, sin curso, sin registro de personas, sin acta de aceptación.</p></div>
</div>

<h2 id="for-whom">Para quién es</h2>
<ul>
<li><strong>Quien desarrolla y debe declarar el uso de IA.</strong> Algunos proyectos piden un trailer <code>Assisted-by</code> en el mensaje del commit. Steerbook lo imprime, con cifras que se pueden respaldar. <a href="[[link:trailer]]">Declarar el uso de IA en commits</a></li>
<li><strong>Equipos que supervisan agentes.</strong> Una definición común de qué es un encargo, una interrupción o un rechazo, probada con un corpus público de [[n_cases]] casos. Nada sale del equipo si no lo envías tú.</li>
<li><strong>Personas que quieren llevarse un registro de su trabajo de supervisión.</strong> La credencial queda en tu propia wallet. Sin cuenta, sin registro, sin servidor de por medio.</li>
</ul>

<h2 id="example">Un ejemplo real</h2>
<p>Estas cifras las lee de los archivos de ejemplo del repositorio el script que construye esta web: tres sesiones sintéticas del corpus de conformidad, firmadas con una clave desechable.</p>
[[c:rec_table]]
<p>Sobre estos registros, la credencial Steerbook informa: sesiones [[ex_sessions]], encargos de la persona [[ex_prompts]], interrupciones [[ex_interruptions]], llamadas a herramientas rechazadas [[ex_rejections]], llamadas a herramientas del agente [[ex_tool_calls]]. Para una sesión, <code>steerbook trailer</code> imprime esto para el mensaje del commit (la salida está en inglés):</p>
[[c:trailer]]

<div class="note" id="not">
<h2>Lo que no es</h2>
<ul>
<li>No es una certificación ni un sello.</li>
<li>No es una prueba conforme al art. 14 o al art. 26 del Reglamento de IA. <a href="[[link:oversight]]">Por qué no</a></li>
<li>No es un registro de personas ni un acta de aceptación.</li>
<li>Las credenciales son autoemitidas. Lo que se puede comprobar es que no han cambiado y que se reproducen desde los logs.</li>
</ul>
</div>

<h2 id="open">Abierto, y honesto con sus límites</h2>
<p>El código es Apache-2.0; la especificación, el esquema, las reglas y el corpus son CC BY 4.0. La <a href="[[gh:docs/SPEC.md]]">especificación</a> ([[spec_version]], borrador del [[spec_date]]) está en inglés. El repositorio tiene [[n_tests]] funciones de prueba en [[n_test_files]] archivos y un corpus de conformidad de [[n_cases]] casos sintéticos.</p>
<p>Solo existe el lector de Claude Code. El lector de Cursor no está construido: su formato de sesión no está especificado públicamente y no hay señal de rechazo. <a href="[[gh:docs/CURSOR.md]]">Las razones están escritas</a>. Los nombres de los comandos y la mayoría de los mensajes de la herramienta siguen en alemán.</p>
<p><a href="[[link:verify]]">Verificar una credencial</a> · <a href="[[link:faq]]">Preguntas frecuentes</a></p>
""",
}

P["how"] = {
    "title": "Cómo funciona Steerbook: del log a la credencial",
    "desc": "Paso a paso: Steerbook lee el log de sesión de tu agente, escribe un registro firmado de recuentos y hashes y emite una credencial Open Badges 3.0 que es tuya.",
    "kicker": "Cómo funciona",
    "h1": "Cómo convierte Steerbook un log de sesión en una credencial",
    "lead": "Seis pasos, todos en tu equipo. Solo sale de él lo que decidas compartir: una credencial firmada, un registro de sesión o un trailer de commit.",
    "body": """
<h2 id="steps">Los pasos</h2>
<ol class="steps">
<li><strong>Tu agente escribe su log.</strong> Claude Code guarda cada sesión como un archivo JSONL. Steerbook no cambia eso.</li>
<li><strong>Un hook pone la sesión en cola (opcional).</strong> <code>steerbook hook-sessionend</code> se ejecuta cuando termina una sesión de Claude Code, añade una línea a una cola y lanza el procesamiento en segundo plano. Nunca se instala solo: es un ajuste permanente y necesita tu sí. <code>steerbook hook-install</code> muestra lo que añadiría a tus ajustes de Claude Code y solo escribe con <code>--apply</code>; <code>steerbook hook-remove</code> quita exactamente esa entrada. No lee el log, así que es rápido; las pruebas miden menos de un segundo con un log de 50 MB. Sin el hook, ejecuta <code>steerbook extract &lt;log.jsonl&gt;</code> a mano.</li>
<li><strong>La cola se convierte en registros firmados.</strong> <code>steerbook abarbeiten</code> (lo lanza el hook; también puedes ejecutarlo a mano) escribe un registro por sesión en <code>~/.steerbook/records/</code>. Una sesión continuada con un log más largo sustituye a su registro anterior. Lo que no se puede procesar se anota, con el motivo pero nunca con contenido, en <code>~/.steerbook/fehler.jsonl</code>; <code>steerbook status</code> muestra si llegan sesiones.</li>
<li><strong>Tú emites la credencial.</strong> <code>steerbook ausstellen -o steerbook.jwt</code> agrega los registros en una credencial Open Badges 3.0 con [[n_metrics]] métricas. Vale [[valid_days]] días y enumera los registros como evidencia.</li>
<li><strong>Opcionalmente, la credencial de supervisión.</strong> <code>steerbook aufsicht -o aufsicht.jwt</code> aplica las <a href="[[link:oversight]]#levels">reglas públicas</a> o te dice qué falta para el nivel 1.</li>
<li><strong>Cualquiera la verifica.</strong> Con <code>steerbook pruefen</code> o con una sola página HTML que no necesita red. <a href="[[link:verify]]">Verificar una credencial</a></li>
</ol>

<h2 id="record">Qué contiene un registro de sesión</h2>
<ul>
<li>Nombre y versión de la herramienta, y los modelos vistos en la sesión.</li>
<li>Inicio, fin y segundos activos (la suma de los huecos entre entradas del log de 600 segundos o menos).</li>
<li>Dos referencias con sal (sesión y proyecto) que solo tú puedes recalcular, porque la sal es tuya.</li>
<li>Hash SHA-256 y tamaño del archivo de log en bruto, para poder vincular el registro con el log del que sale.</li>
<li>Contadores de la persona, del agente y del resultado (commits, ejecuciones de pruebas).</li>
<li>La versión y el hash de las reglas que contaron, y la lista de campos que dependen de una heurística.</li>
</ul>
<p>No contiene encargos textuales, ni respuestas del modelo, ni rutas, ni nombres de archivo. Todos los objetos del esquema son cerrados, así que nada más puede colarse.</p>

<h2 id="human">Qué cuenta como persona</h2>
<ul>
<li><strong>Encargos</strong>: mensajes que escribiste, incluidos los que quedaron en cola mientras el agente trabajaba.</li>
<li><strong>Interrupciones</strong>: detuviste al agente. <strong>Intervenciones</strong>: interrupciones más tus mensajes entregados a mitad de turno.</li>
<li><strong>Rechazos</strong>: llamadas a herramientas que rechazaste cuando se te preguntó. <strong>Aprobaciones</strong>: llamadas que permitiste de forma expresa cuando se te preguntó.</li>
<li><strong>Tomas de control</strong>: editaste la propuesta de cambio del agente antes de aceptarla.</li>
<li><strong>Correcciones</strong> y <strong>ediciones externas</strong> son heurísticas y cada registro las marca como tales.</li>
</ul>
<p>Todo lo que hacen los subagentes cuenta para el agente, nunca para ti. Los mensajes de otras sesiones, de programadores de tareas, de coordinadores o del sistema nunca cuentan como persona.</p>

<h2 id="metrics">Las [[n_metrics]] métricas</h2>
[[c:metric_list]]
<p>Cada métrica tiene una fórmula pública. Las tasas se escriben con un decimal, se calculan con enteros y se redondean con la mitad hacia arriba. La credencial identifica las reglas por su hash.</p>

<h2 id="commands">La herramienta de línea de comandos</h2>
[[c:commands]]
<p>Instálala desde un clon del repositorio con Python [[python]] o superior: <code>python3 -m venv .venv &amp;&amp; .venv/bin/pip install -e .</code> Los nombres de los comandos están en alemán, y la mayoría de los mensajes también; la especificación está en inglés.</p>

<h2 id="limits">Límites que conviene conocer</h2>
<ul>
<li>Hoy solo se pueden leer logs de Claude Code. El lector de Cursor no está construido; el formato es abierto para que otros añadan lectores.</li>
<li>Claude Code cambia el formato de su log sin avisar. <code>steerbook struktur</code> avisa de valores desconocidos en los campos de los que depende el recuento (código 1), de modo que la deriva se nota en lugar de contar mal en silencio.</li>
<li>El hook solo recibe el log principal. Las llamadas a herramientas de los subagentes faltan en el recuento de llamadas del agente; tus propios mensajes están en el log principal de todos modos.</li>
</ul>
<p>Más: <a href="[[gh:docs/SPEC.md]]">especificación</a>, <a href="[[gh:docs/HOOK.md]]">configurar el hook</a>, <a href="[[gh:docs/STRUKTUR.md]]">deriva del formato</a>.</p>
""",
}

P["verify"] = {
    "title": "Verificar una credencial Steerbook sin red ni subidas",
    "desc": "Comprueba una credencial Steerbook con un archivo HTML sin red o en la línea de comandos, y recuenta las cifras desde los registros de sesión y los logs.",
    "kicker": "Verificación",
    "h1": "Verificar una credencial Steerbook sin conexión",
    "lead": "Quien recibe una credencial puede comprobarla sin fiarse de quien la envió y sin enviarla a ninguna parte. Esta web no ejecuta ningún verificador ni sube nada.",
    "body": """
<h2 id="ways">Dos formas de verificar</h2>
<ul>
<li><strong>La página de verificación.</strong> <code>steerbook pruefseite -o verify.html</code> escribe un archivo HTML con las comprobaciones y las reglas conocidas incluidas. No carga nada de la red. Ábrelo en un navegador, pega la credencial o carga el archivo y, si quieres, añade una lista de revocación. La firma se comprueba con WebCrypto del navegador, que funciona desde un archivo local o por https. Los textos de esa página están hoy en alemán.</li>
<li><strong>La línea de comandos.</strong> <code>steerbook pruefen steerbook.jwt</code> ejecuta las mismas comprobaciones en el mismo orden. Con <code>--records &lt;carpeta&gt;</code> y <code>--protokolle &lt;carpeta&gt;</code> recuenta.</li>
</ul>
<p>La página la genera la herramienta en lugar de alojarse aquí, de modo que siempre lleva las reglas de la versión que instalaste.</p>

<h2 id="checks">Qué se comprueba, en este orden</h2>
<ol>
<li>Tamaño (como máximo [[max_chars]] caracteres).</li>
<li>Firma: RS256, clave del <code>did:jwk</code>, al menos 2048 bits, sin cabeceras adicionales.</li>
<li>Forma: tipos, contexto, campos obligatorios; la clave pertenece al emisor; los claims coinciden con la credencial.</li>
<li>Periodo de validez, y que las reglas sean conocidas.</li>
<li>Cada resultado tiene descripción y valor; el número de sesiones coincide con el número de evidencias.</li>
<li>Revocación, si indicas una lista de estado.</li>
</ol>
<p>Una credencial autoemitida siempre se señala con una advertencia. Es a propósito: solo dice que titular y emisor son la misma persona.</p>

<h2 id="recount">Recontar desde registros y logs</h2>
<p>Con los registros, el verificador comprueba que cada evidencia está presente y firmada por el emisor, y recalcula todos los resultados a partir de ellos. Con los logs de sesión originales recuenta cada registro desde el log cuyo SHA-256 coincide, sin los campos con sal. Eso significa aquí «reproducible»: quien tenga los logs llega a las mismas cifras.</p>

<h2 id="example">Qué contiene una credencial</h2>
<p>Los valores de abajo los lee del archivo de ejemplo <code>steerbook.json</code> del repositorio el script que construye esta web.</p>
[[c:cred_table]]

<div class="note">
<h2>Qué significa un resultado verde</h2>
<ul>
<li>Significa: la credencial no ha cambiado, la firma corresponde a la clave que figura en ella y las cifras son coherentes con la evidencia que aportaste.</li>
<li>No significa que alguien aparte del titular la haya confirmado.</li>
<li>No prueba que el propio log de sesión sea auténtico; el log es un archivo del titular.</li>
<li>No juzga si la supervisión fue buena.</li>
</ul>
</div>

<h2 id="tested">Cómo se prueba el verificador</h2>
<p>El verificador de Python y la página HTML ejecutan las mismas comprobaciones y se prueban uno contra otro con las mismas entradas; en el repositorio hay [[n_test_files]] archivos de prueba con [[n_tests]] funciones de prueba en total (la página HTML se ejecuta en Node.js). Entre los casos hay credenciales manipuladas, caducadas, aún no válidas, firmadas con otra clave y revocadas. Una credencial solo se puede revocar si su titular publica una lista de revocación en una dirección https propia; si no, sigue vigente [[valid_days]] días.</p>
<p>Siguiente: <a href="[[link:oversight]]">qué es y qué no es la credencial de supervisión</a> · <a href="[[gh:docs/SPEC.md]]">especificación, sección 6</a></p>
""",
}

P["oversight"] = {
    "title": "Supervisión humana de la IA: lo que Steerbook no es",
    "desc": "La credencial de supervisión cuenta cuántas veces una persona interrumpió o rechazó a un agente de IA. No es certificación ni prueba del Reglamento de IA.",
    "kicker": "Supervisión humana · Reglamento de IA",
    "h1": "Supervisión humana de agentes de IA: qué muestra Steerbook y qué no",
    "lead": "Steerbook puede mostrar cuántas veces una persona interrumpió a un agente de IA, rechazó una de sus llamadas a herramientas o cambió su propuesta, contado desde el log del propio agente. No muestra que la supervisión fuera adecuada, y no es una prueba conforme al Reglamento de IA.",
    "body": """
<h2 id="shows">Qué puede mostrar</h2>
<p>Por sesión: cuántos encargos escribiste, cuántas veces detuviste al agente, cuántas llamadas a herramientas rechazaste y cuántas propuestas cambiaste antes de aceptarlas. Entre sesiones: los mismos recuentos sumados, más tasas como las intervenciones por hora activa. Todo se puede recalcular desde el log por cualquiera que lo tenga.</p>

<h2 id="levels">La credencial de supervisión</h2>
<p>La credencial de supervisión tiene el mismo formato que la credencial Steerbook (en el código y en los datos se sigue llamando <em>Aufsichtsnachweis</em>). Su nivel se deriva de tus registros de los últimos [[window_days]] días con reglas públicas; un nivel solo vale si se alcanzan todos sus valores mínimos.</p>
[[c:levels_table]]
<ul>
<li>Intervenciones significa aquí intervenciones, rechazos y tomas de control juntos.</li>
<li>Una tasa de cero significa que nunca intervino. Entonces no hay credencial, por muchas sesiones que haya, y si no se alcanza el nivel 1 no se emite ninguna; <code>steerbook aufsicht</code> dice qué falta.</li>
<li>Se exigen varios días distintos, como protección contra producir todas las sesiones en un solo día.</li>
<li>La credencial vale [[valid_days]] días.</li>
<li>Los umbrales son un borrador y no están calibrados con datos reales. Son públicos para que cualquiera pueda discutirlos.</li>
</ul>
[[c:sup_table]]

<div class="note" id="not">
<h2>Lo que no es</h2>
<ul>
<li>No es una certificación, ni un sello, ni un permiso, ni un examen, ni un curso.</li>
<li>No es una prueba conforme al art. 14 o al art. 26 del Reglamento de IA.</li>
<li>No es un registro de personas ni un acta de aceptación.</li>
<li>Es autoemitida: titular y emisor son la misma persona. Lo que se puede comprobar es que no ha cambiado y que se reproduce desde los logs.</li>
</ul>
</div>

<h2 id="limits">Límites de las cifras</h2>
<ul>
<li>Cuenta eventos, no criterio. Aprobarlo todo nunca alcanza un nivel, porque una tasa de cero no da credencial. Pero los recuentos por sí solos no dicen si una persona leyó lo que aprobó.</li>
<li>No prueba que el log sea auténtico. Prueba que la credencial es coherente con los logs entregados.</li>
<li>Algunos campos son heurísticas (correcciones, ediciones externas, commits, ejecuciones de pruebas). Cada registro de sesión las enumera.</li>
<li>Hoy solo se cuentan sesiones de Claude Code.</li>
</ul>

<h2 id="ai-act">Sobre el Reglamento de IA</h2>
<p>El art. 14 del Reglamento (UE) 2024/1689 exige que los sistemas de IA de alto riesgo se diseñen de modo que personas físicas puedan supervisarlos con eficacia. El art. 26 fija obligaciones para quienes despliegan esos sistemas, entre ellas encomendar la supervisión a personas con la competencia, la formación y la autoridad necesarias. Si esos artículos se aplican a tu caso y cómo es una cuestión jurídica; Steerbook no afirma nada al respecto y nada en esta web es asesoramiento legal.</p>
<p>Lo que Steerbook puede ser, si alguien te lo pide, es una descripción recalculable de lo que hiciste en sesiones con agentes, entregada junto a tu propia documentación. Si vale para algo lo decide quien lo pide, no Steerbook.</p>
<p>Véase también: <a href="[[link:verify]]">verificar una credencial</a> · <a href="[[gh:src/steerbook/regeln/aufsicht-v0.1.yaml]]">las reglas</a> · <a href="[[link:faq]]">preguntas frecuentes</a></p>
""",
}

P["trailer"] = {
    "title": "Declarar el uso de IA en commits con Assisted-by",
    "desc": "Declara la ayuda de IA en un commit con un trailer Assisted-by y un párrafo de changelog sacados de un registro de Steerbook, sin contenido de la sesión.",
    "kicker": "Declaración en el commit",
    "h1": "Declarar el uso de IA en commits con el trailer Assisted-by",
    "lead": "Algunos proyectos piden a quien contribuye que diga cuándo una herramienta de IA ayudó a escribir un cambio. Steerbook imprime, desde un registro de sesión, el trailer y un breve párrafo de changelog, con cifras pero sin contenido de la sesión.",
    "body": """
<h2 id="usage">Uso</h2>
<p><code>steerbook trailer &lt;record.json&gt; [--zusammenfassung]</code> imprime el trailer y, con <code>--zusammenfassung</code>, delante un párrafo de changelog en inglés. La salida de abajo es el ejemplo del repositorio, generado desde uno de los tres registros de ejemplo:</p>
[[c:trailer]]
<ul>
<li><code>Assisted-by:</code> nombra la herramienta, su versión y el modelo.</li>
<li><code>Steerbook-Record:</code> es el trailer propio y opcional de Steerbook, con el identificador del registro, para que quien revise pueda consultar las cifras. Se omite con <code>--ohne-record</code>.</li>
<li>La herramienta nunca escribe <code>Signed-off-by</code>. Esa línea sigue siendo tuya.</li>
<li>El texto contiene solo cifras. Sin encargos textuales, sin rutas, sin nombres de archivo.</li>
<li><code>git interpret-trailers --parse</code> lee los trailers; las pruebas lo comprueban con tres formas de mensaje.</li>
</ul>

<h2 id="auto">Añadirlo a cada commit automáticamente</h2>
<p><code>steerbook git-hook-install</code> muestra lo que configuraría; con <code>--apply</code> escribe un hook <code>prepare-commit-msg</code> en el repositorio. Desde entonces cada <code>git commit</code> recibe el trailer <code>Assisted-by</code> de la última sesión que corrió en la misma carpeta, con un máximo de 12 horas. No se añade nada si no hay tal sesión, en merges y squashes, ni cuando el trailer ya está (así que <code>--amend</code> no lo duplica). El hook nunca bloquea un commit y nunca sobrescribe un hook que no sea de Steerbook. <code>steerbook git-hook-remove</code> lo quita. <code>steerbook trailer --aktuell</code> muestra lo que añadiría.</p>
<p>La asociación se hace por la carpeta: la sesión tiene que haber corrido en la carpeta donde se ejecuta <code>git commit</code>, normalmente la raíz del repositorio.</p>

<h2 id="why">Por qué esta forma</h2>
<p>La política de herramientas de IA del proyecto LLVM pide un trailer en el mensaje del commit como <code>Assisted-by: &lt;name of code assistant&gt;</code> y no fija el formato del valor. La documentación del kernel de Linux sobre contenido generado no nombra un trailer fijo y pide transparencia en el changelog: qué herramientas, un resumen de la ayuda y cómo se probó. Steerbook ofrece ambas cosas: el trailer y un párrafo con las cifras. Las fuentes están citadas en <a href="[[gh:docs/TRAILER.md]]">docs/TRAILER.md</a> (leídas el 6.11.2026); consulta la política vigente de tu proyecto, que puede diferir.</p>

<h2 id="honest">Lo que no hace</h2>
<ul>
<li>No decide si tu proyecto acepta cambios asistidos por IA.</li>
<li>No certifica la calidad del cambio ni la de tu revisión.</li>
<li>Solo lee sesiones de Claude Code.</li>
</ul>
<p>Siguiente: <a href="[[link:how]]">cómo funciona Steerbook</a> · <a href="[[link:oversight]]">lo que no es</a></p>
""",
}

P["faq"] = {
    "title": "Preguntas frecuentes sobre Steerbook: IA, datos, límites",
    "desc": "Respuestas breves sobre Steerbook: qué cuenta, qué sale de tu equipo, qué herramientas lee, qué no es y cómo se verifica una credencial.",
    "kicker": "Preguntas frecuentes",
    "h1": "Steerbook: preguntas frecuentes",
    "lead": "Respuestas directas, también a las incómodas.",
    "body": "<div class=\"faq\">[[faq]]</div>",
}

L["faq"] = [
    ("¿Qué es Steerbook?",
     "<p>Software de código abierto que cuenta, desde el log del propio agente de IA, lo que una persona hizo en sesiones con él (encargos, interrupciones, llamadas a herramientas rechazadas, tomas de control). Crea registros de sesión firmados y credenciales Open Badges 3.0 que cualquiera puede verificar. Véase <a href=\"[[link:how]]\">cómo funciona</a>.</p>"),
    ("¿Se puede demostrar el uso de IA?",
     "<p>Steerbook no detecta si algo lo escribió una IA. Documenta lo que tú hiciste en sesiones con un agente, contado desde tu propio log. Es una descripción recalculable de tu participación, no una prueba de cómo se produjo un texto o un código.</p>"),
    ("¿Cómo demuestro la supervisión humana de un agente de IA?",
     "<p>Con una credencial Steerbook o una credencial de supervisión que otros puedan verificar por sí mismos. Ambas son recuentos de tus logs y autoemitidas. <a href=\"[[link:oversight]]\">Aquí se explica qué muestra y qué no.</a></p>"),
    ("¿Es Steerbook una certificación o una prueba del Reglamento de IA?",
     "<p>No. No es una certificación, ni un sello, ni una prueba conforme al art. 14 o al art. 26 del Reglamento de IA. Las credenciales son autoemitidas. <a href=\"[[link:oversight]]\">Qué muestra y qué no.</a></p>"),
    ("¿Qué significa «human in the loop» aquí?",
     "<p>Que una persona participa en las decisiones. Steerbook no lo decide: cuenta los momentos de una sesión en los que las acciones de la persona quedan en el log: encargos, interrupciones, rechazos, tomas de control.</p>"),
    ("¿Qué datos salen de mi equipo?",
     "<p>Ninguno por sí solo. Steerbook no tiene subida ni servidor. Un registro de sesión contiene solo recuentos, tiempos y hashes, con referencias con sal en lugar de identificadores; nunca encargos textuales, respuestas del modelo, rutas ni nombres de archivo. Lo que envías a otros lo decides tú.</p>"),
    ("¿Qué herramientas de IA soporta?",
     "<p>Hoy solo Claude Code (logs de sesión JSONL). El lector de Cursor no está construido, porque el formato de sesión de Cursor no está especificado públicamente y no registra ninguna señal de rechazo. El formato y un corpus de [[n_cases]] casos de conformidad son abiertos para que otras herramientas añadan lectores.</p>"),
    ("¿Alguien puede falsificar las cifras?",
     "<p>Un titular no puede cambiar una credencial firmada sin que se note, y quien tenga los logs puede recontar cada registro. Pero el log es un archivo del propio titular, así que Steerbook no puede probar que sea auténtico. Toma una credencial como coherente, reproducible y autoatestiguada, no como confirmada.</p>"),
    ("¿Juzga qué tan bien supervisé al agente?",
     "<p>No. Cuenta eventos. Los niveles de la credencial de supervisión son umbrales sobre esos recuentos; son un borrador y no están calibrados con datos reales.</p>"),
    ("¿Necesito una cuenta o un registro?",
     "<p>No. Tu clave es un <code>did:jwk</code> en una wallet local; no hay registro en red, ni lista de personas, ni acta de aceptación.</p>"),
    ("¿Cuánto dura una credencial y se puede revocar?",
     "<p>[[valid_days]] días. La revocación es opcional: solo funciona si publicas una W3C Bitstring Status List en una dirección https propia.</p>"),
    ("¿Cómo verifico una credencial que recibí?",
     "<p>Con <code>steerbook pruefen</code> o con la página de verificación sin red que escribe <code>steerbook pruefseite</code>. Véase <a href=\"[[link:verify]]\">verificar una credencial</a>.</p>"),
    ("¿Cómo declaro la ayuda de IA en un commit?",
     "<p><code>steerbook trailer</code> imprime un trailer <code>Assisted-by</code> y un párrafo de changelog. Véase <a href=\"[[link:trailer]]\">declarar el uso de IA en commits</a>.</p>"),
    ("¿Qué licencia tiene?",
     "<p>El código es Apache-2.0. La especificación, el esquema, las reglas y el corpus son CC BY 4.0. El código está en <a href=\"[[ghroot]]\">GitHub</a>.</p>"),
    ("¿Hay un servicio alojado?",
     "<p>No. El repositorio contiene una herramienta de línea de comandos y una página de verificación. Esta web es documentación.</p>"),
]
