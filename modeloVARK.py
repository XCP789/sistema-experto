# 1. BASE DE CONOCIMIENTO (Hechos y Reglas)

# Conjunto de hechos conocidos en formato de tripletas lógicas: (sujeto, predicado, objeto)
hechos = {
    # Ontología: define cuáles son los 5 estilos válidos dentro del modelo VARK
    ("visual", "es_un", "estilo"),
    ("auditivo", "es_un", "estilo"),
    ("lectura_escritura", "es_un", "estilo"),
    ("kinestesico", "es_un", "estilo"),
    ("multimodal", "es_un", "estilo"),

    # Condiciones de apoyo: vincula cada estilo con el tipo de representación que necesita
    ("visual", "requiere", "representacion_grafica"),
    ("auditivo", "requiere", "representacion_auditiva"),
    ("lectura_escritura", "requiere", "representacion_textual"),
    ("kinestesico", "requiere", "representacion_practica"),
    ("multimodal", "requiere", "varias_modalidades"),

    # Técnicas de estudio: asocia cada estilo con sus estrategias recomendadas
    ("visual", "tecnica", "mapas mentales, diagramas de flujo y codificación por colores"),
    ("auditivo", "tecnica", "grabación de audios, debates y explicaciones en voz alta"),
    ("lectura_escritura", "tecnica", "elaboración de apuntes, listas estructuradas y resúmenes"),
    ("kinestesico", "tecnica", "prácticas físicas, simulaciones, laboratorios y casos reales"),
    ("multimodal", "tecnica", "integración flexible de las técnicas de sus estilos dominantes"),
}

# Diccionario con textos explicativos para mostrarle al usuario el significado de su resultado
descripciones_estilo = {
    "visual": "procesas y retienes mejor la información cuando se presenta de forma espacial mediante imágenes, esquemas, gráficos y relaciones visuales.",
    "auditivo": "aprendes con mayor eficacia al escuchar explicaciones, dialogar, debatir ideas y verbalizar los conceptos en voz alta.",
    "lectura_escritura": "tienes afinidad por la palabra escrita; asimilas mejor los conceptos leyendo textos detallados, tomando notas y redactando resúmenes.",
    "kinestesico": "comprendes y memorizas mejor a través de la experiencia directa, la práctica, el movimiento y la aplicación en situaciones reales.",
    "multimodal": "no dependes de un único canal sensorial, sino que combinas múltiples formas de representación para construir tu aprendizaje."
}

# Base de Reglas en formato Cláusulas de Horn (cabeza <- cuerpo)
# Si se cumplen todas las condiciones del 'cuerpo', entonces se deduce la 'cabeza'
reglas = [
    # Regla 1 (r1): Deduce si un estudiante (?X) pertenece al estilo Visual
    {
        "nombre": "Regla 1 (Clasificación Visual)",
        "cabeza": ("?X", "tiene_estilo", "visual"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_grafica"),
            ("visual", "es_un", "estilo"),
            ("visual", "requiere", "representacion_grafica")
        ]
    },
    # Regla 2 (r2): Deduce si un estudiante (?X) pertenece al estilo Auditivo
    {
        "nombre": "Regla 2 (Clasificación Auditiva)",
        "cabeza": ("?X", "tiene_estilo", "auditivo"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_auditiva"),
            ("auditivo", "es_un", "estilo"),
            ("auditivo", "requiere", "representacion_auditiva")
        ]
    },
    # Regla 3 (r3): Deduce si un estudiante (?X) pertenece al estilo Lectura/Escritura
    {
        "nombre": "Regla 3 (Clasificación Lectura/Escritura)",
        "cabeza": ("?X", "tiene_estilo", "lectura_escritura"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_textual"),
            ("lectura_escritura", "es_un", "estilo"),
            ("lectura_escritura", "requiere", "representacion_textual")
        ]
    },
    # Regla 4 (r4): Deduce si un estudiante (?X) pertenece al estilo Kinestésico
    {
        "nombre": "Regla 4 (Clasificación Kinestésica)",
        "cabeza": ("?X", "tiene_estilo", "kinestesico"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_practica"),
            ("kinestesico", "es_un", "estilo"),
            ("kinestesico", "requiere", "representacion_practica")
        ]
    },
    # Regla 5 (r5): Deduce si un estudiante (?X) pertenece al estilo Multimodal (empate)
    {
        "nombre": "Regla 5 (Clasificación Multimodal)",
        "cabeza": ("?X", "tiene_estilo", "multimodal"),
        "cuerpo": [
            ("?X", "prefiere", "varias_modalidades"),
            ("multimodal", "es_un", "estilo"),
            ("multimodal", "requiere", "varias_modalidades")
        ]
    },
    # Regla 6 (r6): Encadena el estilo inferido (?E) con su técnica de estudio (?T)
    {
        "nombre": "Regla 6 (Asignación de Técnica)",
        "cabeza": ("?X", "recomendar_tecnica", "?T"),
        "cuerpo": [
            ("?X", "tiene_estilo", "?E"),
            ("?E", "tecnica", "?T")
        ]
    }
]

# 2. MOTOR DE INFERENCIA (Unificación y Resolución SLD con Traza)

# Revisa si una palabra es una incógnita lógica (empieza con '?') o un dato fijo
def es_variable(termino):
    return isinstance(termino, str) and termino.startswith("?")

# Busca en el diccionario 'sustituciones' el valor real de una variable,
# siguiendo la cadena si una variable apunta a otra (ej. ?Tecnica -> ?T -> 'mapas mentales')
def resolver_valor(termino, sustituciones):
    while es_variable(termino) and termino in sustituciones:
        termino = sustituciones[termino]
    return termino

# Reemplaza las variables conocidas dentro de una tupla de 3 elementos por sus valores reales
def aplicar_sustitucion(tupla, sustituciones):
    return tuple(resolver_valor(elem, sustituciones) for elem in tupla)

# Empareja dos tuplas (sujeto, predicado, objeto) comparando posición por posición
def unificar(meta, objetivo, sustituciones):
    # Se copia el diccionario para no alterar las anotaciones previas si la unificación falla
    nueva_sust = sustituciones.copy()
    
    for m, o in zip(meta, objetivo):
        # Obtiene el valor actual de ambos términos antes de compararlos
        m = resolver_valor(m, nueva_sust)
        o = resolver_valor(o, nueva_sust)

        if m == o:
            # Si ambos términos son idénticos, esta posición coincide
            continue
        elif es_variable(m):
            # Si la meta tiene una incógnita, se le asigna el valor del objetivo
            nueva_sust[m] = o
        elif es_variable(o):
            # Si el objetivo (regla) tiene una incógnita, toma el valor de la meta
            nueva_sust[o] = m
        else:
            # Si ambos son datos fijos pero distintos, las tuplas no encajan (fallo)
            return None
            
    # Devuelve el diccionario actualizado con las nuevas equivalencias encontradas
    return nueva_sust

# Algoritmo SLD: realiza encadenamiento hacia atrás con backtracking y guarda la traza
def resolver_sld(metas, sustituciones=None, traza=None):
    # Inicializa la libreta de sustituciones y la lista de pasos en la primera llamada
    if sustituciones is None:
        sustituciones = {}
    if traza is None:
        traza = []

    # Caso base: si ya no quedan metas por demostrar, se encontró una solución válida
    if not metas:
        yield sustituciones, traza
        return

    # Selección de izquierda a derecha: toma la primera meta pendiente y rellena sus variables
    meta_actual = aplicar_sustitucion(metas[0], sustituciones)
    metas_restantes = metas[1:]

    # Paso 1: Intentar demostrar la meta actual buscando coincidencias directas en 'hechos'
    for hecho in hechos:
        sust = unificar(meta_actual, hecho, sustituciones)
        if sust is not None:
            # Si coincide con un hecho, avanza recursivamente con las metas restantes
            yield from resolver_sld(
                metas_restantes,
                sust,
                traza + [f"Hecho verificado: {hecho}"]
            )

    # Paso 2: Intentar demostrar la meta actual unificando con la 'cabeza' de las 'reglas'
    for regla in reglas:
        sust = unificar(meta_actual, regla["cabeza"], sustituciones)
        if sust is not None:
            # Sustituye la meta actual por las condiciones del 'cuerpo' de la regla
            nuevas_metas = regla["cuerpo"] + metas_restantes
            # Si alguna submeta falla más adelante, Python retrocede (backtracking) a la siguiente regla
            yield from resolver_sld(
                nuevas_metas,
                sust,
                traza + [f"Regla disparada: {regla['nombre']}"]
            )

# 3. INTERFAZ DE CONEXIÓN CON EL FORMULARIO

# Recibe el nombre del usuario y el diccionario de puntajes calculado en el formulario:
# {'visual': int, 'auditivo': int, 'lectura_escritura': int, 'kinestesico': int}
# Inserta los hechos en la base de conocimiento, ejecuta el motor SLD e imprime el reporte
def diagnosticar_usuario(usuario, puntajes):
    # Traduce cada categoría del formulario al predicado requerido por la ontología VARK
    mapa_representacion = {
        "visual": "representacion_grafica",
        "auditivo": "representacion_auditiva",
        "lectura_escritura": "representacion_textual",
        "kinestesico": "representacion_practica"
    }

    # Identifica el puntaje más alto y qué estilo(s) lo alcanzaron
    max_puntos = max(puntajes.values())
    ganadores = [estilo for estilo, pts in puntajes.items() if pts == max_puntos]

    # Agrega dinámicamente el hecho de preferencia del usuario a la Base de Conocimiento
    if len(ganadores) > 1:
        # Si hay empate entre dos o más estilos, se registra como multimodal
        hechos.add((usuario, "prefiere", "varias_modalidades"))
    else:
        # Si hay un único ganador, se registra su representación específica
        hechos.add((usuario, "prefiere", mapa_representacion[ganadores[0]]))

    # Consulta principal al motor SLD: deduce la técnica recomendada y captura la traza
    soluciones = list(resolver_sld([(usuario, "recomendar_tecnica", "?Tecnica")]))
    sust, traza = soluciones[0]

    # Consulta auxiliar al motor SLD para obtener el nombre exacto del estilo inferido
    sol_estilo = list(resolver_sld([(usuario, "tiene_estilo", "?Estilo")]))
    estilo_inferido = resolver_valor("?Estilo", sol_estilo[0][0])
    tecnica_general = resolver_valor("?Tecnica", sust)

    # Despliegue del desglose de puntos obtenidos por categoría
    print("\n" + "=" * 65)
    print("DIAGNÓSTICO DEL SISTEMA EXPERTO VARK")
    print("Puntaje por categoría:")
    for est, pts in puntajes.items():
        print(f"  - {est.upper():<20}: {pts} pts")

    print("\n" + "-" * 50)
    print(f"RESULTADO FINAL: Estilo {estilo_inferido.upper()}")
    print("-" * 50)

    # Construcción de la explicación pedagógica según si hubo empate o ganador único
    if estilo_inferido == "multimodal":
        nombres_empatados = ", ".join(e.upper() for e in ganadores)
        print("¿Por qué obtuviste este resultado?")
        print(f"Se produjo un empate en el puntaje máximo ({max_puntos} puntos) entre los estilos:")
        print(f"-> {nombres_empatados}.")
        print(f"Esto significa que {descripciones_estilo['multimodal']}\n")

        print("Métodos y técnicas recomendadas para tus estilos empatados:")
        for est_emp in ganadores:
            # Consulta al motor SLD la técnica individual de cada estilo empatado
            sol_sub = list(resolver_sld([(est_emp, "tecnica", "?TecEspecifica")]))
            tec_esp = resolver_valor("?TecEspecifica", sol_sub[0][0])
            print(f"  * Para tu perfil {est_emp.upper()}: {tec_esp}.")
    else:
        print("¿Por qué obtuviste este resultado?")
        print(f"Obtuviste la puntuación más alta en {estilo_inferido.upper()} ({max_puntos} puntos),")
        print(f"lo que indica que {descripciones_estilo[estilo_inferido]}\n")
        print(f"Técnica de aprendizaje recomendada:\n  * {tecnica_general}.")

    # Imprime el historial paso a paso de los hechos verificados y reglas disparadas
    print("\n" + "-" * 65)
    print("EXPLICACIÓN LÓGICA DEL RESULTADO (Explicación del Motor SLD):")
    for paso in traza:
        print(f"  - {paso}")