from pathlib import Path
import subprocess
import wave


AUDIO_DIR = Path(__file__).resolve().parent
SAMPLE_RATE = 44100

TRACKS = {
    "gilgamesh_full.wav": [
        "gilgamesh_1.mp3",
        "gilgamesh_2.mp3",
        "gilgamesh_3.mp3",
        "gilgamesh_full.wav.src.mp3",
    ],
    "mash_full.wav": [
        "mash_alt_1.mp3",
        "mash_alt_2.mp3",
        "mash_alt_3.mp3",
        "mash_alt_4.mp3",
        "mash_full.wav.src.mp3",
    ],
    "jeanne_full.wav": [
        "jeanne_1.mp3",
        "jeanne_2.mp3",
    ],
    "artoria_full.wav": [
        "artoria_1.mp3",
        "artoria_2.mp3",
        "artoria_3.mp3",
    ],
    "enkidu_full.wav": [
        "enkidu_1.mp3",
        "enkidu_2.mp3",
        "enkidu_3.mp3",
        "enkidu_4.mp3",
    ],
}


def decode_to_wav(mp3_name: str) -> Path:
    wav_path = AUDIO_DIR / f"{Path(mp3_name).stem}.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(AUDIO_DIR / mp3_name),
            "-ac",
            "2",
            "-ar",
            str(SAMPLE_RATE),
            str(wav_path),
        ],
        check=True,
    )
    return wav_path


def read_frames(wav_path: Path):
    with wave.open(str(wav_path), "rb") as source:
        if source.getnchannels() != 2 or source.getsampwidth() != 2:
            raise ValueError(f"Unexpected WAV format: {wav_path}")
        return source.readframes(source.getnframes())


def write_combined(output_name: str, parts):
    output_path = AUDIO_DIR / output_name
    with wave.open(str(output_path), "wb") as target:
        target.setnchannels(2)
        target.setsampwidth(2)
        target.setframerate(SAMPLE_RATE)
        for mp3_name in parts:
            target.writeframes(read_frames(decode_to_wav(mp3_name)))
    print(f"built {output_path.name}")


def main():
    for output_name, parts in TRACKS.items():
        write_combined(output_name, parts)


if __name__ == "__main__":
    main()
