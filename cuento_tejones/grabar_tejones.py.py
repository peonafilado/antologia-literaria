import asyncio
import json
import os
import edge_tts

# Carpeta donde esta este script (para guardar los 3 archivos ahi mismo)
CARPETA = os.path.dirname(os.path.abspath(__file__))

# Elenco oficial
YOLANDA = ("es-NI-YolandaNeural", "-3%", "+0Hz")
FEDERICO = ("es-NI-FedericoNeural", "-6%", "-4Hz")
CRIPTO = ("es-MX-JorgeNeural", "+7%", "+28Hz")

# Cada bloque corresponde a un parrafo exacto de index.html (indice 0 al 11)
GUION = [
    # 0: Titulo
    [
        (YOLANDA, "La casa de la grieta abierta."),
    ],
    # 1: Escena 1
    [
        (YOLANDA, "En el fondo de un huerto viejo, bajo losas de piedra que los hombres llamaban suelo, vivía una próspera comunidad de tejones. Era una madriguera robusta: tenía despensas bien surtidas, raíces tejidas como columnas y una gran puerta de madera resinosa que los abuelos habían levantado para abrigar a la familia de los inviernos crudos."),
    ],
    # 2: Escena 2 - parrafo 1
    [
        (YOLANDA, "Pero los más jóvenes de la casa, especialmente un joven tejón llamado Cripto, se habían vuelto ciegos a lo evidente."),
    ],
    # 3: Escena 2 - parrafo 2 (Yolanda + Cripto)
    [
        (YOLANDA, "Cada vez que Cripto salía a buscar frutos, dejaba la puerta principal abierta de par en par, permitiendo que el viento helado de la noche entrara a sacudir las camas de todos. Cuando terminaba de comer los arándanos dulces, dejaba los restos tirados en medio del pasillo principal, y si una rama espinosa bloqueaba el paso o un trozo de corteza sucia estorbaba en el suelo, la pisaba con desdén murmurando:"),
        (CRIPTO, "Que lo mueva otro. Para eso están los viejos. ¿Acaso es mi culpa que el suelo esté desordenado?"),
    ],
    # 4: Escena 3 - parrafo 1 (Yolanda + Viejo sabio Federico)
    [
        (YOLANDA, "Un día, el viejo tejón sabio, que tenía el lomo plateado por los años y los ojos llenos de horizontes, lo llamó aparte y le dijo con voz serena:"),
        (FEDERICO, "Cripto, te pasas la vida habitando esta casa, pero actúas como si fueras un extraño que espera el tren en una estación ajena. Quien no cuida la puerta de su refugio, invita a la intemperie; quien deja la basura donde pisa, convierte su propio nido en un basurero."),
    ],
    # 5: Escena 3 - parrafo 2 (Yolanda + Cripto)
    [
        (YOLANDA, "Cripto se encogió de hombros, riendo con soberbia."),
        (CRIPTO, "¿Y qué importa? La madriguera es grande y siempre habrá alguien que limpie mis huellas."),
    ],
    # 6: Escena 4 - parrafo 1
    [
        (YOLANDA, "Esa misma tarde, una tormenta feroz se desató sobre el bosque. El viento soplaba con furia de lobo hambriento. Cripto, cansado de jugar, regresó corriendo a la madriguera buscando calor. Pero al llegar, se dio cuenta de algo terrible: la puerta principal, que él había dejado mal cerrada por la mañana, se había desencajado por completo con la fuerza del viento. La lluvia había entrado a raudales, inundando las despensas, arruinando las camas de hojas secas y convirtiendo el suelo en un lodazal helado."),
    ],
    # 7: Escena 4 - parrafo 2
    [
        (YOLANDA, "Los demás tejones intentaban salvar lo poco que quedaba, tiritando de frío. Nadie lo regañó; nadie le gritó. Simplemente lo miraron con una profunda y silenciosa tristeza."),
    ],
    # 8: Escena 4 - parrafo 3
    [
        (YOLANDA, "Cripto se quedó parado en medio del lodo, con las patas frías. En ese instante, comprendió la lección del viejo sabio. Comprendió que una casa no es un espacio físico que se mantiene en pie solo por milagro, sino un tejido frágil sostenido por las manos de todos. Si uno descuida la puerta, todos sufren la intemperie; si uno deja la basura en el suelo, ensucia el esfuerzo de quienes lo aman."),
    ],
    # 9: Escena 5 - parrafo 1
    [
        (YOLANDA, "Con los ojos anegados en lágrimas, las primeras verdaderas de su vida, Cripto se agachó. Tomó una escoba de ramas secas, comenzó a barrer el lodo con sus propias garras, secó el suelo y, por primera vez, cerró la puerta de la madriguera con ambas manos, asegurándola con firmeza."),
    ],
    # 10: Escena 5 - parrafo 2
    [
        (YOLANDA, "Desde aquel día, Cripto entendió que pertenecer a un hogar no es un derecho de nacimiento que te otorga sirvientes, sino un compromiso sagrado de cuidado. Porque lo que no se cuida con las propias manos, termina por perderse en el viento."),
    ],
    # 11: Escena 5 - Moraleja
    [
        (YOLANDA, "Moraleja ética. El verdadero sentido de pertenencia en el hogar nace cuando comprendemos que cada detalle de orden, limpieza y protección no es una carga impuesta por los padres, sino la prueba más clara de que amamos el lugar que habitamos y respetamos a quienes lo sostienen con su sacrificio. Quien no cuida su casa, termina destruyendo su propio refugio."),
    ],
]

def duracion_mp3_exacta(datos: bytes) -> float:
    """Calcula la duracion exacta en segundos leyendo las tramas del MP3 (sin desfase)."""
    bitrates_v1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
    bitrates_v2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
    sr_table = {
        3: [44100, 48000, 32000],
        2: [22050, 24000, 16000],
        0: [11025, 12000, 8000],
    }
    i = 0
    n = len(datos)
    total = 0.0
    while i < n - 4:
        if datos[i] == 0xFF and (datos[i + 1] & 0xE0) == 0xE0:
            ver = (datos[i + 1] >> 3) & 0x03
            layer = (datos[i + 1] >> 1) & 0x03
            br_idx = (datos[i + 2] >> 4) & 0x0F
            sr_idx = (datos[i + 2] >> 2) & 0x03
            pad = (datos[i + 2] >> 1) & 0x01
            if ver in sr_table and layer == 1 and 0 < br_idx < 15 and sr_idx < 3:
                br = (bitrates_v1[br_idx] if ver == 3 else bitrates_v2[br_idx]) * 1000
                sr = sr_table[ver][sr_idx]
                muestras = 1152 if ver == 3 else 576
                tam = int((muestras / 8) * br / sr) + pad
                if tam > 0 and i + tam <= n:
                    total += muestras / sr
                    i += tam
                    continue
        i += 1
    return total

def formato_srt(seg: float) -> str:
    horas = int(seg // 3600)
    minutos = int((seg % 3600) // 60)
    segundos = int(seg % 60)
    milis = int(round((seg - int(seg)) * 1000))
    if milis == 1000:
        segundos += 1
        milis = 0
    return f"{horas:02d}:{minutos:02d}:{segundos:02d},{milis:03d}"

async def producir_cuento():
    ruta_mp3 = os.path.join(CARPETA, "audio.mp3")
    ruta_srt = os.path.join(CARPETA, "subtitulos.srt")
    ruta_js = os.path.join(CARPETA, "tiempos.js")

    tiempo_actual = 0.0
    tiempos_parrafos = []
    indice_srt = 1

    print("Grabando La casa de la grieta abierta con el elenco oficial...")

    with open(ruta_mp3, "wb") as mp3_out, open(ruta_srt, "w", encoding="utf-8") as srt_out:
        for num_p, segmentos in enumerate(GUION):
            inicio_parrafo = tiempo_actual
            for (voz, rate, pitch), texto in segmentos:
                buffer = bytearray()
                comunicador = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch)
                async for chunk in comunicador.stream():
                    if chunk["type"] == "audio":
                        buffer.extend(chunk["data"])
                mp3_out.write(buffer)
                dur = duracion_mp3_exacta(bytes(buffer))
                if dur <= 0:
                    dur = max(1.5, len(texto.split()) * 0.4)

                srt_out.write(
                    f"{indice_srt}\n"
                    f"{formato_srt(tiempo_actual)} --> {formato_srt(tiempo_actual + dur)}\n"
                    f"{texto}\n\n"
                )
                indice_srt += 1
                tiempo_actual += dur

            tiempos_parrafos.append({
                "inicio": round(inicio_parrafo, 3),
                "fin": round(tiempo_actual, 3)
            })
            print(f"  Parrafo {num_p + 1}/{len(GUION)} listo ({tiempo_actual:.1f}s)")

    with open(ruta_js, "w", encoding="utf-8") as js_out:
        js_out.write("window.TIEMPOS_CUENTO = " + json.dumps(tiempos_parrafos, indent=2) + ";\n")

    print("\n¡PRODUCCION TERMINADA!")
    print("Se crearon en tu carpeta: audio.mp3, subtitulos.srt y tiempos.js")

asyncio.run(producir_cuento())