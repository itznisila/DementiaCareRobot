
from modules.llm import generate_response
from modules.speech_to_text import (
    record_audio,
    transcribe_audio
)
from modules.text_to_speech import speak


def main():

    print("=" * 50)
    print("       INTELLIGENT COMPANION AI")
    print("=" * 50)

    print("Voice assistant is ready!")
    print("Press ENTER to speak.")
    print("Type 'exit' to quit.\n")

    while True:

        command = input(
            "\nPress ENTER to talk or type exit: "
        )

        if command.lower() == "exit":
            print("Goodbye!")
            break

        # 1. Record user's voice
        audio_path = record_audio()

        # 2. Convert voice into text
        user_message = transcribe_audio(audio_path)

        if not user_message:
            print("No speech detected. Try again.")
            continue

        # 3. Generate LLM response
        print("\nAssistant is thinking...")

        assistant_response = generate_response(
            user_message
        )

        print("\nAssistant:", assistant_response)

        # 4. Convert response into speech
        speak(assistant_response)


if __name__ == "__main__":
    main()
