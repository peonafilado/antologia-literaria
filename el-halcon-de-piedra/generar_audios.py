import asyncio
import json
import os
import edge_tts

ELENCO = {
    "Narrador": ("es-NI-FedericoNeural", "+0%", "+0Hz"),
    "Madre":    ("es-NI-YolandaNeural",  "+0%", "+0Hz"),
    "Kael":     ("es-MX-JorgeNeural",    "+7%", "+28Hz"),
    "Bruno":    ("es-CR-JuanNeural",     "+5%", "+22Hz"),
    "Cuervo":   ("es-NI-FedericoNeural", "-8%", "-18Hz"),
}

async def generar_todo():
    os.makedirs("audio", exist_ok=True)

    with open("guion_escenas.json", "r", encoding="utf-8") as f:
        escenas = json.load(f)

    for item in escenas:
        num = item["escena"]
        actor = item["actor"]
        texto = item["texto"]
        voz, velocidad, tono = ELENCO.get(actor, ELENCO["Narrador"])
        salida = f"audio/p{num}.mp3"

        print(f"Grabando escena {num} ({actor}) -> {salida}...")
        comunicador = edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono)
        await comunicador.save(salida)

    # Ajusta index.html automáticamente para reproducir .mp3
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            html = f.read()
        if "audio/p${num}.wav" in html:
            html = html.replace("audio/p${num}.wav", "audio/p${num}.mp3")
            with open("index.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("index.html actualizado a .mp3 automáticamente.")

    print("\n¡LISTO! Los 14 audios ya están en la carpeta audio/. Abre index.html para probar.")

asyncio.run(generar_todo())