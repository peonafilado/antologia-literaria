import asyncio
import os
import re
import edge_tts

# Elenco oficial: (voz_neural, rate_base, pitch_base)
ACTORES = {
    "mujer_adulta": ("es-NI-YolandaNeural", -4,   0),
    "nino":         ("es-MX-JorgeNeural",    6,  13),
    "anciano":      ("es-ES-AlvaroNeural", -14,  -9),
}

# Moduladores dramaticos: (delta_rate, delta_pitch, delta_vol)
MODULADORES = {
    "normal":      (  0,  0,   0),
    "exclamacion": ( +8, +6, +30),
    "suspenso":    (-14, -4, -10),
    "pregunta":    ( -5, +4, +12),
    "grave":       (-10, -4, +10),
}

def detectar_intencion(frase):
    texto = frase.strip()
    if "¡" in texto or "!" in texto:
        return "exclamacion"
    if "..." in texto or "…" in texto:
        return "suspenso"
    if "¿" in texto or "?" in texto:
        return "pregunta"
    return "normal"

def dividir_en_unidades(parrafo):
    partes = re.split(r'(?<=[.!?…])\s+', parrafo.strip())
    return [p for p in partes if p]

def formatear_parametros(actor_clave, intencion):
    voz, rate_base, pitch_base = ACTORES[actor_clave]
    d_rate, d_pitch, d_vol = MODULADORES[intencion]
    rate_final = max(-40, min(40, rate_base + d_rate))
    pitch_final = max(-25, min(25, pitch_base + d_pitch))
    vol_final = max(-30, min(50, d_vol))
    return (voz, f"{rate_final:+d}%", f"{pitch_final:+d}Hz", f"{vol_final:+d}%")

GUION_PARRAFOS = [
    # Escena 1
    [
        ("mujer_adulta", "Aquella tarde de sábado olía a pan recién horneado en la esquina del barrio. Tomás salió de la panadería de Doña Clara apretando su bolsa tibia de rosquillas y, justo al cruzar la puerta, algo brilló entre las baldosas de la acera: una moneda dorada, grande y reluciente, que parecía sonreírle desde el suelo.", None),
    ],
    # Escena 2
    [
        ("nino", "¡Es mía! ¡Qué suerte tuve hoy!", "exclamacion"),
        ("mujer_adulta", "susurró Tomás con los ojos iluminados, levantando la moneda rápidamente y guardándola en el fondo de su bolsillo.", "normal"),
        ("nino", "Con esto podré comprarme ese trompo de madera pintado que tanto he mirado en la vitrina.", "normal"),
    ],
    # Escena 3
    [
        ("mujer_adulta", "Pero apenas dio tres pasos calle abajo, algo extraño empezó a suceder. La moneda no pesaba casi nada, y sin embargo parecía volverse tan pesada como una piedra y tan caliente como una brasa. Cada vez que chocaba contra su pierna, a Tomás le daba un pequeño brinco en el pecho.", None),
    ],
    # Escena 4
    [
        ("mujer_adulta", "De pronto, Tomás escuchó unos pasos lentos detrás de él. Era Don Mateo, el abuelito del barrio, que regresaba despacio con la mirada pegada al suelo y las manos buscando con apuro en los bolsillos de su suéter.", "normal"),
        ("anciano", "¿Dónde se habrá caído?", "pregunta"),
        ("mujer_adulta", "murmuró con voz triste.", "normal"),
        ("anciano", "Era la moneda para comprar la leche y el pan de la cena...", "suspenso"),
    ],
    # Escena 5
    [
        ("mujer_adulta", "Tomás se quedó quieto bajo la sombra del árbol de mangos. Miró hacia la juguetería que brillaba al final de la cuadra y luego miró las manos temblorosas de Don Mateo. En ese instante sintió que la moneda le quemaba el bolsillo más fuerte que nunca, pero ya sabía exactamente qué hacer para apagar ese fuego.", None),
    ],
    # Escena 6
    [
        ("mujer_adulta", "Respiró hondo, dio media vuelta y corrió hacia el anciano con la palma abierta.", "normal"),
        ("nino", "¡Don Mateo, espere!", "exclamacion"),
        ("mujer_adulta", "exclamó con voz clara y sincera.", "normal"),
        ("nino", "Se le cayó esta moneda frente a la panadería. La encontré en la acera y es suya.", "normal"),
    ],
    # Escena 7
    [
        ("mujer_adulta", "El rostro cansado de Don Mateo se iluminó como si hubiera salido el sol de golpe. Tomó la moneda con gratitud y apoyó una mano cariñosa sobre el hombro del niño.", "normal"),
        ("anciano", "Gracias, muchacho valiente.", "normal"),
        ("mujer_adulta", "le dijo con una sonrisa profunda.", "normal"),
        ("anciano", "Hoy devolviste mucho más que una moneda: demostraste que llevas un tesoro mucho más grande en el corazón.", "grave"),
    ],
    # Escena 8
    [
        ("mujer_adulta", "Tomás caminó de regreso a casa con el bolsillo vacío, pero tan liviano que sentía que podía volar. Aunque no compró el trompo aquel día, descubrió que la paz de haber hecho lo correcto brillaba mil veces más que cualquier moneda dorada.", "normal"),
        ("mujer_adulta", "Moraleja. La verdadera honradez se demuestra cuando nadie nos ve; devolver lo que no nos pertenece vacía las manos, pero llena el corazón de paz y dignidad.", "grave"),
    ],
]

async def sintetizar_segmento(actor, texto, intencion_manual=None):
    intencion = intencion_manual or detectar_intencion(texto)
    voz, rate, pitch, volume = formatear_parametros(actor, intencion)
    comunicador = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch, volume=volume)
    audio_bytes = bytearray()
    async for chunk in comunicador.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])
    return bytes(audio_bytes)

async def main():
    os.makedirs("audio", exist_ok=True)
    with open("obra_completa.mp3", "wb") as maestro:
        for idx, turnos in enumerate(GUION_PARRAFOS, start=1):
            ruta_p = os.path.join("audio", f"p{idx}.mp3")
            with open(ruta_p, "wb") as f_p:
                for actor, texto, intencion in turnos:
                    for u in dividir_en_unidades(texto):
                        datos = await sintetizar_segmento(actor, u, intencion)
                        f_p.write(datos)
                        maestro.write(datos)
            print(f"Generado: {ruta_p}")
    print("Listo: audio/p1.mp3 hasta audio/p8.mp3 y obra_completa.mp3 creados.")

asyncio.run(main())
