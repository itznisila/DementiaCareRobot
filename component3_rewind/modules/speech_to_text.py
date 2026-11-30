
import sounddevice as sd
import soundfile as sf

from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq()

AUDIO_DIR = Path("audio")
AUDIO_DIR.mkdir(exist_ok=True)

SAMPLE_RATE = 16000
DURATION = 6


def record_audio():

    print("\nListening... Speak now!")

    recording = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    audio_path = AUDIO_DIR / "input.wav"

    sf.write(
        audio_path,
        recording,
        SAMPLE_RATE
    )

    print("Recording completed.")

    return audio_path


def transcribe_audio(audio_path):

    print("Converting speech to text...")

    with open(audio_path, "rb") as audio_file:

        transcription = client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3-turbo",
            language="en",
            response_format="json"
        )

    text = transcription.text.strip()

    print("You said:", text)

    return text
