# ==============================================================================
# 1. IMPORTACIÓN DE LIBRERÍAS
# ==============================================================================
import os
import sys
import io
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
import modeloVARK  # Importamos tu archivo con las reglas y el motor de inferencia


# ==============================================================================
# 2. BANCO DE 16 PREGUNTAS Y PUNTAJES OCULTOS
# ==============================================================================
PREGUNTAS_VARK = [
    # --- BLOQUE 1: Enfoque Visual ---
    ("1. Cuando necesitas llegar a una dirección nueva en la ciudad, ¿qué prefieres hacer?", [
        ("a", "Consultar un mapa digital o un croquis con las calles dibujadas.", {"visual": 4}),
        ("b", "Pedirle a alguien que te explique con voz clara por dónde ir.", {"auditivo": 3}),
        ("c", "Leer las indicaciones escritas paso a paso con nombres de calles.", {"lectura_escritura": 2}),
        ("d", "Caminar en dirección al lugar e ir orientándote sobre la marcha.", {"kinestesico": 1}),
    ]),
    ("2. Al revisar los resultados de un proyecto, te resulta más claro:", [
        ("a", "Ver gráficas de barras, infografías y comparativas visuales.", {"visual": 4}),
        ("b", "Escuchar un resumen hablado de los logros alcanzados.", {"auditivo": 2}),
        ("c", "Leer un informe detallado con tablas de datos y conclusiones.", {"lectura_escritura": 3}),
        ("d", "Analizar un prototipo funcional o caso aplicado del proyecto.", {"kinestesico": 1}),
    ]),
    ("3. Si estás organizando tus apuntes para estudiar un tema complejo:", [
        ("a", "Usas diagramas, flechas, esquemas y marcadores de colores.", {"visual": 4}),
        ("b", "Grabas notas de voz explicando el tema con tus propias palabras.", {"auditivo": 2}),
        ("c", "Redactas resúmenes ordenados con títulos y viñetas.", {"lectura_escritura": 3}),
        ("d", "Armas tarjetas manipulables o resuelves ejercicios prácticos.", {"kinestesico": 1}),
    ]),
    ("4. Cuando eliges una película o serie nueva para ver:", [
        ("a", "Te guías por el tráiler, la fotografía o el diseño del póster.", {"visual": 4}),
        ("b", "Escuchas lo que te cuentan tus amigos sobre la historia.", {"auditivo": 3}),
        ("c", "Lees la sinopsis completa y las críticas escritas.", {"lectura_escritura": 2}),
        ("d", "Pones el primer episodio para experimentar si te atrapa.", {"kinestesico": 1}),
    ]),

    # --- BLOQUE 2: Enfoque Auditivo ---
    ("5. En una clase o conferencia, ¿qué hace que recuerdes mejor el tema?", [
        ("a", "Las diapositivas con imágenes y esquemas en pantalla.", {"visual": 2}),
        ("b", "El tono de voz del expositor, las anécdotas y los debates.", {"auditivo": 4}),
        ("c", "El material de lectura y las notas que copias del pizarrón.", {"lectura_escritura": 3}),
        ("d", "Las dinámicas grupales y demostraciones en vivo.", {"kinestesico": 1}),
    ]),
    ("6. Si tienes un problema técnico con un programa en tu computadora:", [
        ("a", "Buscas capturas de pantalla que señalen dónde dar clic.", {"visual": 2}),
        ("b", "Llamas a alguien que sepa para que te guíe por teléfono.", {"auditivo": 4}),
        ("c", "Buscas un foro o manual escrito con la solución paso a paso.", {"lectura_escritura": 3}),
        ("d", "Empiezas a probar distintas configuraciones hasta resolverlo.", {"kinestesico": 1}),
    ]),
    ("7. Para memorizar una contraseña, número o dato importante:", [
        ("a", "Visualizas mentalmente cómo se ven los caracteres escritos.", {"visual": 2}),
        ("b", "Lo repites varias veces en voz alta con ritmo.", {"auditivo": 4}),
        ("c", "Lo escribes en una libreta o nota varias veces.", {"lectura_escritura": 3}),
        ("d", "Lo tecleas repetidamente para recordar el movimiento de tus dedos.", {"kinestesico": 1}),
    ]),
    ("8. Cuando quieres aprender sobre un tema de actualidad en tu tiempo libre:", [
        ("a", "Miras documentales o videos explicativos con animaciones.", {"visual": 3}),
        ("b", "Escuchas podcasts, entrevistas o programas de radio.", {"auditivo": 4}),
        ("c", "Lees artículos de opinión, libros o reportajes extensos.", {"lectura_escritura": 2}),
        ("d", "Asistes a talleres presenciales o eventos relacionados.", {"kinestesico": 1}),
    ]),

    # --- BLOQUE 3: Enfoque Lectura/Escritura ---
    ("9. Al preparar una exposición o presentación importante:", [
        ("a", "Diseñas diapositivas muy visuales con pocos textos.", {"visual": 2}),
        ("b", "Ensayas hablando en voz alta sin leer ningún papel.", {"auditivo": 3}),
        ("c", "Escribes un guion estructurado y fichas con todos los puntos clave.", {"lectura_escritura": 4}),
        ("d", "Preparas ejemplos reales o muestras físicas para el público.", {"kinestesico": 1}),
    ]),
    ("10. Cuando compras un aparato electrónico nuevo y quieres configurarlo:", [
        ("a", "Te fijas únicamente en los dibujos del diagrama de inicio rápido.", {"visual": 2}),
        ("b", "Le preguntas a alguien cómo lo configuró.", {"auditivo": 1}),
        ("c", "Lees con detenimiento el manual de instrucciones.", {"lectura_escritura": 4}),
        ("d", "Lo enciendes y vas explorando los menús directamente.", {"kinestesico": 3}),
    ]),
    ("11. Si tienes que dar retroalimentación a un compañero sobre su trabajo:", [
        ("a", "Le muestras ejemplos visuales o esquemas de cómo mejorarlo.", {"visual": 2}),
        ("b", "Conversas con él cara a cara explicándole tus observaciones.", {"auditivo": 3}),
        ("c", "Le envías un documento o mensaje con comentarios redactados.", {"lectura_escritura": 4}),
        ("d", "Te sientas con él a corregir juntos una parte del trabajo.", {"kinestesico": 1}),
    ]),
    ("12. Al investigar un sitio web para aprender una habilidad nueva, valoras más:", [
        ("a", "Su diseño visual, íconos y diagramas explicativos.", {"visual": 3}),
        ("b", "Que incluya audios explicativos o charlas grabadas.", {"auditivo": 1}),
        ("c", "Artículos bien redactados, glosarios y guías descargables.", {"lectura_escritura": 4}),
        ("d", "Ejercicios interactivos y simuladores para practicar.", {"kinestesico": 2}),
    ]),

    # --- BLOQUE 4: Enfoque Kinestésico ---
    ("13. Cuando quieres aprender a cocinar un platillo nuevo:", [
        ("a", "Miras fotografías de cada paso o la presentación final.", {"visual": 2}),
        ("b", "Pides consejos hablados a un familiar o amigo.", {"auditivo": 1}),
        ("c", "Sigues una receta escrita con cantidades y tiempos exactos.", {"lectura_escritura": 3}),
        ("d", "Te metes a la cocina y vas probando e improvisando al momento.", {"kinestesico": 4}),
    ]),
    ("14. Al aprender un deporte o juego de mesa nuevo:", [
        ("a", "Observas esquemas de jugadas o miras una partida.", {"visual": 2}),
        ("b", "Escuchas a alguien explicarte las reglas principales.", {"auditivo": 1}),
        ("c", "Lees el reglamento oficial antes de empezar.", {"lectura_escritura": 3}),
        ("d", "Juegas una ronda de prueba para aprender sobre la acción.", {"kinestesico": 4}),
    ]),
    ("15. Si tienes que explicar una idea compleja a otra persona:", [
        ("a", "Dibujas un esquema o bosquejo en una hoja.", {"visual": 3}),
        ("b", "Se lo explicas conversando y poniendo ejemplos verbales.", {"auditivo": 2}),
        ("c", "Se lo redactas ordenadamente en un mensaje o correo.", {"lectura_escritura": 1}),
        ("d", "Le haces una demostración práctica usando objetos o gestos.", {"kinestesico": 4}),
    ]),
    ("16. Cuando vas a comprar un teléfono o computadora nueva:", [
        ("a", "Te fijas en la estética, colores y videos comparativos.", {"visual": 2}),
        ("b", "Pides recomendaciones habladas a vendedores o conocidos.", {"auditivo": 1}),
        ("c", "Comparas las fichas técnicas y reseñas escritas.", {"lectura_escritura": 3}),
        ("d", "Vas a la tienda física a tocarlo, probar el teclado y sentirlo.", {"kinestesico": 4}),
    ]),
]


# ==============================================================================
# 3. SERVIDOR LOCAL Y CONEXIÓN CON EL SISTEMA EXPERTO
# ==============================================================================
def preparar_preguntas_web():
#   Quita los puntajes ocultos para enviar solo letras y textos al navegador
    lista_publica = []
    for pregunta, opciones in PREGUNTAS_VARK:
        opciones_limpias = []
        for letra, texto, _ in opciones:
            opciones_limpias.append({"letra": letra, "texto": texto})
        lista_publica.append({"pregunta": pregunta, "opciones": opciones_limpias})
    return lista_publica


class ServidorVARK(BaseHTTPRequestHandler):
    # Cuando el navegador abre http://localhost:8000
    def do_GET(self):
        if self.path == "/":
            # Buscar y leer el archivo index.html que está en la misma carpeta
            ruta_html = os.path.join(os.path.dirname(__file__), "index.html")
            with open(ruta_html, "r", encoding="utf-8") as archivo:
                html_base = archivo.read()

            preguntas_json = json.dumps(preparar_preguntas_web(), ensure_ascii=False)
            pagina_lista = html_base.replace("__PREGUNTAS__", preguntas_json)

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(pagina_lista.encode("utf-8"))

    # Cuando el usuario presiona "Obtener Diagnóstico"
    def do_POST(self):
        if self.path == "/diagnosticar":
            tamano = int(self.headers["Content-Length"])
            datos_recibidos = json.loads(self.rfile.read(tamano).decode("utf-8"))

            nombre = datos_recibidos["nombre"]
            respuestas = datos_recibidos["respuestas"]

            # 1. Sumar los puntajes ocultos según las opciones elegidas
            puntajes = {"visual": 0, "auditivo": 0, "lectura_escritura": 0, "kinestesico": 0}
            for i in range(len(respuestas)):
                letra_elegida = respuestas[i]
                opciones_pregunta = PREGUNTAS_VARK[i][1]
                for letra, _, puntos in opciones_pregunta:
                    if letra == letra_elegida:
                        for estilo, valor in puntos.items():
                            puntajes[estilo] += valor

            # 2. Limpiar hechos previos de este usuario por si repite el test
            hechos_viejos = []
            for hecho in modeloVARK.hechos:
                if hecho[0] == nombre and hecho[1] == "prefiere":
                    hechos_viejos.append(hecho)
            for hecho in hechos_viejos:
                modeloVARK.hechos.remove(hecho)

            # 3. Ejecutar el Sistema Experto y capturar lo que imprime en consola
            consola_normal = sys.stdout
            captura_texto = io.StringIO()
            sys.stdout = captura_texto

            modeloVARK.diagnosticar_usuario(nombre, puntajes)

            sys.stdout = consola_normal
            salida_completa = captura_texto.getvalue()

            # 4. Extraer solo el estilo y la recomendación pedagógica (sin la traza técnica)
            estilo_final = "DESCONOCIDO"
            lineas_explicacion = []
            empezar_a_guardar = False

            for linea in salida_completa.splitlines():
                if "RESULTADO FINAL: Estilo " in linea:
                    estilo_final = linea.split("RESULTADO FINAL: Estilo ")[1].strip()
                    empezar_a_guardar = True
                    continue

                if "EXPLICACIÓN LÓGICA" in linea or "TRAZA DE INFERENCIA" in linea:
                    break

                if empezar_a_guardar:
                    if linea.strip().startswith("---") or linea.strip().startswith("==="):
                        continue
                    lineas_explicacion.append(linea)

            # 5. Enviar respuesta a la página web
            respuesta = {
                "nombre": nombre,
                "estilo": estilo_final,
                "puntajes": puntajes,
                "explicacion": "\n".join(lineas_explicacion).strip()
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(respuesta, ensure_ascii=False).encode("utf-8"))

    # Evitar mensajes técnicos extra en la terminal
    def log_message(self, format, *args):
        pass


# ==============================================================================
# 4. INICIO DEL PROGRAMA
# ==============================================================================
if __name__ == "__main__":
    PUERTO = 8000
    direccion = f"http://localhost:{PUERTO}"
    print("Abriendo interfaz web del Sistema Experto VARK en:", direccion)

    HTTPServer.allow_reuse_address = True
    servidor = HTTPServer(("localhost", PUERTO), ServidorVARK)
    webbrowser.open(direccion)
    servidor.serve_forever()