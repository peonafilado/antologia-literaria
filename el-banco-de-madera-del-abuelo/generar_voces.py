import asyncio, json, os
import edge_tts

os.makedirs("audio/tmp", exist_ok=True)

def unir_mp3(lista_archivos, salida):
    with open(salida, "wb") as out:
        for ruta in lista_archivos:
            with open(ruta, "rb") as inp:
                out.write(inp.read())

async def main():
    with open("guion_escenas.json", "r", encoding="utf-8-sig") as f:
        escenas = json.load(f)

    lista_obra = []
    for esc in escenas:
        num = esc["escena"]
        partes = []
        for idx, turno in enumerate(esc["turnos"], start=1):
            tmp_mp3 = f"audio/tmp/e{num}_t{idx}.mp3"
            comm = edge_tts.Communicate(
                text=turno["texto"],
                voice=turno["voz"],
                rate=turno["rate"],
                pitch=turno["pitch"]
            )
            await comm.save(tmp_mp3)
            partes.append(tmp_mp3)

        salida_escena = esc["archivo_audio"]
        if len(partes) == 1:
            os.replace(partes[0], salida_escena)
        else:
            unir_mp3(partes, salida_escena)
        lista_obra.append(salida_escena)
        print(f"OK -> {salida_escena}")

    unir_mp3(lista_obra, "audio/obra_completa.mp3")
    print("LISTO -> audio/obra_completa.mp3")

asyncio.run(main())
