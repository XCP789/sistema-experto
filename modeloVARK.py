# ==============================================================================
# 1. BASE DE CONOCIMIENTO (Hechos y Reglas)
# ==============================================================================

# Conjunto de hechos conocidos en formato de tripletas lógicas: (sujeto, predicado, objeto)
hechos = {
    # Estilos válidos dentro del modelo VARK
    ("visual", "es_un", "estilo"),
    ("auditivo", "es_un", "estilo"),
    ("lectura_escritura", "es_un", "estilo"),
    ("kinestesico", "es_un", "estilo"),
    ("multimodal", "es_un", "estilo"),

    # Condiciones necesarias de cada estilo
    ("visual", "requiere", "representacion_grafica"),
    ("auditivo", "requiere", "representacion_auditiva"),
    ("lectura_escritura", "requiere", "representacion_textual"),
    ("kinestesico", "requiere", "representacion_practica"),
    ("multimodal", "requiere", "varias_modalidades"),

    # Técnicas de estudio asociadas a cada estilo
    ("visual", "tecnica", "mapas mentales, diagramas de flujo y codificación por colores"),
    ("auditivo", "tecnica", "grabación de audios, debates y explicaciones en voz alta"),
    ("lectura_escritura", "tecnica", "elaboración de apuntes, listas estructuradas y resúmenes"),
    ("kinestesico", "tecnica", "prácticas físicas, simulaciones, laboratorios y casos reales"),
    ("multimodal", "tecnica", "integración flexible de las técnicas de sus estilos dominantes"),
}

# Textos explicativos para mostrarle al estudiante el significado de su resultado
descripciones_estilo = {
    "visual": "procesas y retienes mejor la información cuando se presenta de forma espacial mediante imágenes, esquemas, gráficos y relaciones visuales.",
    "auditivo": "aprendes con mayor eficacia al escuchar explicaciones, dialogar, debatir ideas y verbalizar los conceptos en voz alta.",
    "lectura_escritura": "tienes afinidad por la palabra escrita; asimilas mejor los conceptos leyendo textos detallados, tomando notas y redactando resúmenes.",
    "kinestesico": "comprendes y memorizas mejor a través de la experiencia directa, la práctica, el movimiento y la aplicación en situaciones reales.",
    "multimodal": "no dependes de un único canal sensorial, sino que combinas múltiples formas de representación para construir tu aprendizaje."
}

# Base de Reglas en formato Cláusulas de Horn (cabeza <- cuerpo)
reglas = [
    # Regla 1: Estilo Visual
    {
        "cabeza": ("?X", "tiene_estilo", "visual"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_grafica"),
            ("visual", "es_un", "estilo"),
            ("visual", "requiere", "representacion_grafica")
        ]
    },
    # Regla 2: Estilo Auditivo
    {
        "cabeza": ("?X", "tiene_estilo", "auditivo"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_auditiva"),
            ("auditivo", "es_un", "estilo"),
            ("auditivo", "requiere", "representacion_auditiva")
        ]
    },
    # Regla 3: Estilo Lectura/Escritura
    {
        "cabeza": ("?X", "tiene_estilo", "lectura_escritura"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_textual"),
            ("lectura_escritura", "es_un", "estilo"),
            ("lectura_escritura", "requiere", "representacion_textual")
        ]
    },
    # Regla 4: Estilo Kinestésico
    {
        "cabeza": ("?X", "tiene_estilo", "kinestesico"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_practica"),
            ("kinestesico", "es_un", "estilo"),
            ("kinestesico", "requiere", "representacion_practica")
        ]
    },
    # Regla 5: Estilo Multimodal (empate)
    {
        "cabeza": ("?X", "tiene_estilo", "multimodal"),
        "cuerpo": [
            ("?X", "prefiere", "varias_modalidades"),
            ("multimodal", "es_un", "estilo"),
            ("multimodal", "requiere", "varias_modalidades")
        ]
    },
    # Regla 6: Encadena el estilo inferido (?E) con su técnica de estudio (?T)
    {
        "cabeza": ("?X", "recomendar_tecnica", "?T"),
        "cuerpo": [
            ("?X", "tiene_estilo", "?E"),
            ("?E", "tecnica", "?T")
        ]
    }
]


# ==============================================================================
# 2. MOTOR DE INFERENCIA (Unificación y Resolución SLD)
# ==============================================================================

# Revisa si una palabra es una incógnita lógica (empieza con '?')
def es_variable(termino):
    return isinstance(termino, str) and termino.startswith("?")

# Busca el valor final de una variable siguiendo la cadena de sustituciones
def resolver_valor(termino, sustituciones):
    while es_variable(termino) and termino in sustituciones:
        termino = sustituciones[termino]
    return termino

# Reemplaza las variables conocidas dentro de una tupla por sus valores reales
def aplicar_sustitucion(tupla, sustituciones):
    return tuple(resolver_valor(elem, sustituciones) for elem in tupla)

# Empareja dos tuplas (sujeto, predicado, objeto) comparando posición por posición
def unificar(meta, objetivo, sustituciones):
    nueva_sust = sustituciones.copy()

    for m, o in zip(meta, objetivo):
        m = resolver_valor(m, nueva_sust)
        o = resolver_valor(o, nueva_sust)

        if m == o:
            continue
        elif es_variable(m):
            nueva_sust[m] = o
        elif es_variable(o):
            nueva_sust[o] = m
        else:
            return None

    return nueva_sust

# Algoritmo SLD: encadenamiento hacia atrás con retroceso (backtracking)
def resolver_sld(metas, sustituciones=None):
    if sustituciones is None:
        sustituciones = {}

    # Caso base: si ya no quedan metas por demostrar, se encontró una solución
    if not metas:
        yield sustituciones
        return

    meta_actual = aplicar_sustitucion(metas[0], sustituciones)
    metas_restantes = metas[1:]

    # Paso 1: Buscar coincidencias directas en los hechos
    for hecho in hechos:
        sust = unificar(meta_actual, hecho, sustituciones)
        if sust is not None:
            yield from resolver_sld(metas_restantes, sust)

    # Paso 2: Buscar coincidencias con la cabeza de las reglas
    for regla in reglas:
        sust = unificar(meta_actual, regla["cabeza"], sustituciones)
        if sust is not None:
            nuevas_metas = regla["cuerpo"] + metas_restantes
            yield from resolver_sld(nuevas_metas, sust)


# ==============================================================================
# 3. CONEXIÓN CON LA INTERFAZ WEB
# ==============================================================================

def diagnosticar_usuario(usuario, puntajes):
    mapa_representacion = {
        "visual": "representacion_grafica",
        "auditivo": "representacion_auditiva",
        "lectura_escritura": "representacion_textual",
        "kinestesico": "representacion_practica"
    }

    # Identifica el puntaje más alto y qué estilo(s) lo alcanzaron
    max_puntos = max(puntajes.values())
    ganadores = [estilo for estilo, pts in puntajes.items() if pts == max_puntos]

    # Agrega el hecho de preferencia del usuario a la Base de Conocimiento
    if len(ganadores) > 1:
        hechos.add((usuario, "prefiere", "varias_modalidades"))
    else:
        hechos.add((usuario, "prefiere", mapa_representacion[ganadores[0]]))

    # Consulta al motor SLD para deducir tanto el estilo (?E) como la técnica (?Tecnica)
    soluciones = list(resolver_sld([(usuario, "recomendar_tecnica", "?Tecnica")]))
    sust = soluciones[0]

    estilo_inferido = resolver_valor("?E", sust)
    tecnica_general = resolver_valor("?Tecnica", sust)

    # Salida que captura interfaz.py para mostrar en la página web
    print(f"RESULTADO FINAL: Estilo {estilo_inferido.upper()}")

    if estilo_inferido == "multimodal":
        nombres_empatados = ", ".join(e.upper() for e in ganadores)
        print("¿Por qué obtuviste este resultado?")
        print(f"Se produjo un empate en el puntaje máximo ({max_puntos} puntos) entre los estilos:")
        print(f"-> {nombres_empatados}.")
        print(f"Esto significa que {descripciones_estilo['multimodal']}\n")

        print("Métodos y técnicas recomendadas para tus estilos empatados:")
        for est_emp in ganadores:
            sol_sub = list(resolver_sld([(est_emp, "tecnica", "?TecEspecifica")]))
            tec_esp = resolver_valor("?TecEspecifica", sol_sub[0])
            print(f"  * Para tu perfil {est_emp.upper()}: {tec_esp}.")
    else:
        print("¿Por qué obtuviste este resultado?")
        print(f"Obtuviste la puntuación más alta en {estilo_inferido.upper()} ({max_puntos} puntos),")
        print(f"lo que indica que {descripciones_estilo[estilo_inferido]}\n")
        print(f"Técnica de aprendizaje recomendada:\n   {tecnica_general}.")