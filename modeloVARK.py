# ==============================================================================
# 1. BASE DE CONOCIMIENTO (Hechos y Reglas)
# ==============================================================================
hechos = {
    # Ontología de estilos de aprendizaje VARK
    ("visual", "es_un", "estilo"),
    ("auditivo", "es_un", "estilo"),
    ("lectura_escritura", "es_un", "estilo"),
    ("kinestesico", "es_un", "estilo"),
    ("multimodal", "es_un", "estilo"),

    # Condiciones de apoyo para cada estilo
    ("visual", "requiere", "representacion_grafica"),
    ("auditivo", "requiere", "representacion_auditiva"),
    ("lectura_escritura", "requiere", "representacion_textual"),
    ("kinestesico", "requiere", "representacion_practica"),
    ("multimodal", "requiere", "varias_modalidades"),

    # Técnicas de aprendizaje efectivas para cada estilo
    ("visual", "tecnica", "mapas mentales, diagramas de flujo y codificación por colores"),
    ("auditivo", "tecnica", "grabación de audios, debates y explicaciones en voz alta"),
    ("lectura_escritura", "tecnica", "elaboración de apuntes, listas estructuradas y resúmenes"),
    ("kinestesico", "tecnica", "prácticas físicas, simulaciones, laboratorios y casos reales"),
    ("multimodal", "tecnica", "integración flexible de las técnicas de sus estilos dominantes"),
}

# Descripciones pedagógicas para construir la explicación al usuario
descripciones_estilo = {
    "visual": "procesas y retienes mejor la información cuando se presenta de forma espacial mediante imágenes, esquemas, gráficos y relaciones visuales.",
    "auditivo": "aprendes con mayor eficacia al escuchar explicaciones, dialogar, debatir ideas y verbalizar los conceptos en voz alta.",
    "lectura_escritura": "tienes afinidad por la palabra escrita; asimilas mejor los conceptos leyendo textos detallados, tomando notas y redactando resúmenes.",
    "kinestesico": "comprendes y memorizas mejor a través de la experiencia directa, la práctica, el movimiento y la aplicación en situaciones reales.",
    "multimodal": "no dependes de un único canal sensorial, sino que combinas múltiples formas de representación para construir tu aprendizaje."
}

# Reglas de Inferencia (Cláusulas de Horn: cabeza <- cuerpo)
reglas = [
    # Regla 1 (r1): Estilo Visual
    {
        "nombre": "Regla 1 (Clasificación Visual)",
        "cabeza": ("?X", "tiene_estilo", "visual"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_grafica"),
            ("visual", "es_un", "estilo"),
            ("visual", "requiere", "representacion_grafica")
        ]
    },
    # Regla 2 (r2): Estilo Auditivo
    {
        "nombre": "Regla 2 (Clasificación Auditiva)",
        "cabeza": ("?X", "tiene_estilo", "auditivo"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_auditiva"),
            ("auditivo", "es_un", "estilo"),
            ("auditivo", "requiere", "representacion_auditiva")
        ]
    },
    # Regla 3 (r3): Estilo Lectura/Escritura
    {
        "nombre": "Regla 3 (Clasificación Lectura/Escritura)",
        "cabeza": ("?X", "tiene_estilo", "lectura_escritura"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_textual"),
            ("lectura_escritura", "es_un", "estilo"),
            ("lectura_escritura", "requiere", "representacion_textual")
        ]
    },
    # Regla 4 (r4): Estilo Kinestésico
    {
        "nombre": "Regla 4 (Clasificación Kinestésica)",
        "cabeza": ("?X", "tiene_estilo", "kinestesico"),
        "cuerpo": [
            ("?X", "prefiere", "representacion_practica"),
            ("kinestesico", "es_un", "estilo"),
            ("kinestesico", "requiere", "representacion_practica")
        ]
    },
    # Regla 5 (r5): Estilo Multimodal
    {
        "nombre": "Regla 5 (Clasificación Multimodal)",
        "cabeza": ("?X", "tiene_estilo", "multimodal"),
        "cuerpo": [
            ("?X", "prefiere", "varias_modalidades"),
            ("multimodal", "es_un", "estilo"),
            ("multimodal", "requiere", "varias_modalidades")
        ]
    },
    # Regla 6 (r6): Recomendación de técnica a partir del estilo inferido
    {
        "nombre": "Regla 6 (Asignación de Técnica)",
        "cabeza": ("?X", "recomendar_tecnica", "?T"),
        "cuerpo": [
            ("?X", "tiene_estilo", "?E"),
            ("?E", "tecnica", "?T")
        ]
    }
]

# ==============================================================================
# 2. MOTOR DE INFERENCIA (Unificación y Resolución SLD con Traza)
# ==============================================================================
def es_variable(termino):
    return isinstance(termino, str) and termino.startswith("?")

def resolver_valor(termino, sustituciones):
    """Sigue la cadena de sustituciones hasta encontrar el valor final."""
    while es_variable(termino) and termino in sustituciones:
        termino = sustituciones[termino]
    return termino

def aplicar_sustitucion(tupla, sustituciones):
    return tuple(resolver_valor(elem, sustituciones) for elem in tupla)

def unificar(meta, objetivo, sustituciones):
    """Empareja dos tuplas (sujeto, predicado, objeto)."""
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

def resolver_sld(metas, sustituciones=None, traza=None):
    """Algoritmo SLD: encadenamiento hacia atrás con backtracking y registro de reglas."""
    if sustituciones is None:
        sustituciones = {}
    if traza is None:
        traza = []

    # Caso base: éxito
    if not metas:
        yield sustituciones, traza
        return

    meta_actual = aplicar_sustitucion(metas[0], sustituciones)
    metas_restantes = metas[1:]

    # Búsqueda en hechos
    for hecho in hechos:
        sust = unificar(meta_actual, hecho, sustituciones)
        if sust is not None:
            yield from resolver_sld(metas_restantes, sust, traza + [f"Hecho verificado: {hecho}"])

    # Búsqueda en reglas
    for regla in reglas:
        sust = unificar(meta_actual, regla["cabeza"], sustituciones)
        if sust is not None:
            nuevas_metas = regla["cuerpo"] + metas_restantes
            yield from resolver_sld(nuevas_metas, sust, traza + [f"Regla disparada: {regla['nombre']}"])

# ==============================================================================
# 3. INTERFAZ DE CONEXIÓN CON EL FORMULARIO
# ==============================================================================
def diagnosticar_usuario(usuario, puntajes):
    # Recibe el diccionario de puntajes totales del formulario:
    #{'visual': int, 'auditivo': int, 'lectura_escritura': int, 'kinestesico': int}
    #Inserta los hechos en la base de conocimiento y ejecuta el motor SLD.
    mapa_representacion = {
        "visual": "representacion_grafica",
        "auditivo": "representacion_auditiva",
        "lectura_escritura": "representacion_textual",
        "kinestesico": "representacion_practica"
    }

    max_puntos = max(puntajes.values())
    ganadores = [estilo for estilo, pts in puntajes.items() if pts == max_puntos]

    # Registrar el hecho de preferencia en la base de conocimiento
    if len(ganadores) > 1:
        hechos.add((usuario, "prefiere", "varias_modalidades"))
    else:
        hechos.add((usuario, "prefiere", mapa_representacion[ganadores[0]]))

    # Ejecutar consulta principal al motor SLD
    soluciones = list(resolver_sld([(usuario, "recomendar_tecnica", "?Tecnica")]))
    sust, traza = soluciones[0]

    # Obtener estilo inferido
    sol_estilo = list(resolver_sld([(usuario, "tiene_estilo", "?Estilo")]))
    estilo_inferido = resolver_valor("?Estilo", sol_estilo[0][0])
    tecnica_general = resolver_valor("?Tecnica", sust)

    # Construir reporte y explicación
    print("\n" + "=" * 65)
    print("DIAGNÓSTICO DEL SISTEMA EXPERTO VARK")
    print("Puntaje por categoría:")
    for est, pts in puntajes.items():
        print(f"  - {est.upper():<20}: {pts} pts")

    print("\n" + "-" * 50)
    print(f"RESULTADO FINAL: Estilo {estilo_inferido.upper()}")
    print("-" * 50)

    # Explicación personalizada según resultado único o empate (multimodal)
    if estilo_inferido == "multimodal":
        nombres_empatados = ", ".join(e.upper() for e in ganadores)
        print(f"¿Por qué obtuviste este resultado?")
        print(f"Se produjo un empate en el puntaje máximo ({max_puntos} puntos) entre los estilos:")
        print(f"-> {nombres_empatados}.")
        print(f"Esto significa que {descripciones_estilo['multimodal']}\n")

        print("Métodos y técnicas recomendadas para tus estilos empatados:")
        for est_emp in ganadores:
            # Consultar al motor SLD la técnica específica de cada estilo empatado
            sol_sub = list(resolver_sld([(est_emp, "tecnica", "?TecEspecifica")]))
            tec_esp = resolver_valor("?TecEspecifica", sol_sub[0][0])
            print(f"  * Para tu perfil {est_emp.upper()}: {tec_esp}.")
    else:
        print(f"¿Por qué obtuviste este resultado?")
        print(f"Obtuviste la puntuación más alta en {estilo_inferido.upper()} ({max_puntos} puntos),")
        print(f"lo que indica que {descripciones_estilo[estilo_inferido]}\n")
        print(f"Técnica de aprendizaje recomendada:\n  * {tecnica_general}.")

    print("\n" + "-" * 65)
    print("TRAZA DE INFERENCIA LÓGICA (Explicación del Motor SLD):")
    for paso in traza:
        print(f"  - {paso}")
    