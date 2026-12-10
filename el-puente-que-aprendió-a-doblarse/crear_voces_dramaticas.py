import asyncio
import os
import re
import edge_tts

ACTORES = {
    "varon_adulto": ("es-NI-FedericoNeural", -2, -2),
    "nino":         ("es-MX-JorgeNeural",     6, 13),
    "anciano":      ("es-ES-AlvaroNeural",  -14, -9),
}

MODULADORES = {
    "normal":      (  0,  0,   0, 0.40),
    "exclamacion": ( +8, +6, +30, 0.65),
    "suspenso":    (-14, -4, -10, 0.70),
    "pregunta":    ( -5, +4, +12, 0.75),
    "grave":       (-15, -6, +20, 0.65),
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
    d_rate, d_pitch, d_vol, pausa = MODULADORES[intencion]
    rate_final = max(-40, min(40, rate_base + d_rate))
    pitch_final = max(-25, min(25, pitch_base + d_pitch))
    vol_final = max(-30, min(50, d_vol))
    return (
        voz,
        f"{rate_final:+d}%",
        f"{pitch_final:+d}Hz",
        f"{vol_final:+d}%",
        pausa,
    )

GUION_PARRAFOS = [
    [
        ("varon_adulto", "En lo alto del Valle de las Brumas, donde el río Piedra Blanca bajaba rugiendo entre peñascos, existía un puente viejo de madera y cuerda construido por los abuelos del pueblo. A diferencia de los puentes rígidos de piedra de la ciudad, aquel puente se mecía apenas cuando soplaba el viento fuerte o cuando pasaba una carreta cargada.", None),
    ],
    [
        ("varon_adulto", "Tomás, un muchacho de once años orgulloso y terco como una mula joven, detestaba ese movimiento. Cada vez que cruzaba hacia la escuela y sentía las tablas ceder un poco bajo sus botas, fruncía el ceño y pateaba los maderos con rabia.", None),
    ],
    [
        ("nino", "Este puente da vergüenza, don Mateo.", "exclamacion"),
        ("varon_adulto", "le dijo una tarde al anciano guardián del río, que revisaba los amarres con calma.", None),
        ("nino", "Un puente de verdad debería ser duro como una roca, sin moverse ni un milímetro.", None),
    ],
    [
        ("anciano", "Fijate bien en aquel roble seco y en esa caña verde de bambú, Tomás.", None),
        ("varon_adulto", "le respondió el anciano con voz tranquila mientras ajustaba una soga gruesa.", None),
        ("anciano", "Cuando llegue el vendaval de esta noche, vas a ver cuál de los dos sigue en pie al amanecer.", "suspenso"),
    ],
    [
        ("varon_adulto", "A medianoche, el cielo se partió en relámpagos y la tormenta cayó con furia sobre el valle. El río creció como una bestia desatada, arrastrando troncos y piedras gigantes contra las bases del barranco.", "grave"),
        ("varon_adulto", "Tomás, empapado bajo la lluvia junto a don Mateo, vio con los ojos muy abiertos cómo el tronco seco y rígido del roble intentaba resistir el golpe del viento sin ceder un ápice...", "suspenso"),
        ("varon_adulto", "¡hasta que sonó un estruendo seco, CRAC, y se partió en dos, cayendo al abismo!", "exclamacion"),
    ],
    [
        ("varon_adulto", "En cambio, el puente viejo crujió, se inclinó con la fuerza de las ráfagas, dejó pasar la furia del agua por debajo y, cuando la racha pasó, volvió suavemente a su lugar sin soltar una sola tabla.", None),
    ],
    [
        ("anciano", "¿Lo ves, muchacho?", "pregunta"),
        ("anciano", "Si este puente hubiera sido rígido como vos querías, la corriente lo habría hecho pedazos hace horas. Doblarte cuando golpea la crisis no te hace débil; te salva la vida.", "grave"),
    ],
    [
        ("varon_adulto", "Al amanecer, cuando el sol volvió a iluminar el valle y el río recuperó su calma, Tomás cruzó el puente despacio. Esta vez no pateó las tablas: apoyó su mano sobre la baranda tibia y comprendió que la verdadera fortaleza no está en ponerse duro frente a la tormenta, sino en saber adaptarse sin perder el rumbo.", None),
    ],
    [
        ("varon_adulto", "La rigidez se quiebra al primer golpe fuerte; la flexibilidad emocional te permite doblarte ante la crisis sin perder tu propósito.", "grave"),
    ],
]

async def sintetizar_segmento(actor, texto, intencion_manual=None):
    intencion = intencion_manual or detectar_intencion(texto)
    voz, rate, pitch, volume, pausa = formatear_parametros(actor, intencion)
    comunicador = edge_tts.Communicate(
        texto, voz, rate=rate, pitch=pitch, volume=volume
    )
    audio_bytes = bytearray()
    async for chunk in comunicador.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])
    if False:
        silencio = edge_tts.Communicate("...", voz, rate="-30%", volume="-50%")
        async for chunk in silencio.stream():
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
                    unidades = dividir_en_unidades(texto)
                    for u in unidades:
                        datos = await sintetizar_segmento(actor, u, intencion)
                        f_p.write(datos)
                        maestro.write(datos)
            print(f"Generado: {ruta_p}")

print("Listo: audio/p1.mp3 hasta audio/p9.mp3 y obra_completa.mp3 creados.")

asyncio.run(main())

