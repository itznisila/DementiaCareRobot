
import sounddevice as sd
import soundfile as sf

from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
import textwrap

load_dotenv()

client = Groq()

AUDIO_DIR = Path("audio")
AUDIO_DIR.mkdir(exist_ok=True)

MODEL = "canopylabs/orpheus-v1-english"
VOICE = "autumn"


def split_text(text, max_length=190):

    words = text.split()
    chunks = []
    current_chunk = ""

    for word in words:

        candidate = (
            current_chunk + " " + word
        ).strip()

        if len(candidate) > max_length:
            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = word

        else:
            current_chunk = candidate

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def speak(text):

    chunks = split_text(text)

    for index, chunk in enumerate(chunks):

        print("Generating speech...")

        response = client.audio.speech.create(
            model=MODEL,
            voice=VOICE,
            input=chunk,
            response_format="wav"
        )

        audio_path = AUDIO_DIR / f"response_{index}.wav"

        response.write_to_file(str(audio_path))

        audio_data, sample_rate = sf.read(audio_path)

        sd.play(audio_data, sample_rate)
        sd.wait()

    print("Finished speaking.")
