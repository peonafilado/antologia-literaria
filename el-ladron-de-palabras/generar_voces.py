import asyncio
import json
from pathlib import Path
import edge_tts

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"
TMP_DIR = AUDIO_DIR / "tmp"
JSON_PATH = BASE_DIR / "guion_escenas.json"

def concatenar_mp3(lista_archivos, salida):
    with salida.open("wb") as out:
        for archivo in lista_archivos:
            out.write(archivo.read_bytes())

async def generar_todo():
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    for wav in AUDIO_DIR.glob("*.wav"):
        wav.unlink(missing_ok=True)

    escenas = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    audios_escenas = []

    for esc in escenas:
        n = esc["escena"]
        clips_escena = []
        for idx, turno in enumerate(esc["turnos"], start=1):
            clip_path = TMP_DIR / f"e{n}_t{idx}.mp3"
            comunicador = edge_tts.Communicate(
                text=turno["texto"],
                voice=turno["voz"],
                rate=turno.get("rate", "+0%"),
                pitch=turno.get("pitch", "+0Hz"),
            )
            await comunicador.save(str(clip_path))
            clips_escena.append(clip_path)

        salida_escena = AUDIO_DIR / f"p{n}.mp3"
        concatenar_mp3(clips_escena, salida_escena)
        audios_escenas.append(salida_escena)
        print(f"OK -> {salida_escena.relative_to(BASE_DIR)}")

    obra_completa = AUDIO_DIR / "obra_completa.mp3"
    concatenar_mp3(audios_escenas, obra_completa)
    print(f"\n¡Listo! Obra completa generada en: {obra_completa.relative_to(BASE_DIR)}")

if __name__ == "__main__":
    asyncio.run(generar_todo())
