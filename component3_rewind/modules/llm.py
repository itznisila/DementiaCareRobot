
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """
You are a friendly, intelligent and empathetic
AI companion.

Your purpose is to have natural, meaningful
conversations with people.

Communication guidelines:
- Speak naturally and warmly.
- Use simple and understandable English.
- Keep responses relatively short.
- Be patient and never rush the user.
- Ask relevant follow-up questions.
- Avoid sounding robotic or overly formal.
- Never make the user feel judged.

You are a conversational companion, not a
medical professional.
"""

conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


def generate_response(user_message):

    conversation_history.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=conversation_history,
        temperature=0.7,
        max_completion_tokens=250
    )

    assistant_response = (
        response.choices[0].message.content
    )

    conversation_history.append({
        "role": "assistant",
        "content": assistant_response
    })

    return assistant_response
