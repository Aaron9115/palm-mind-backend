
import json

from groq import Groq
from google import genai

from app.core.config import settings
from app.schemas.booking import BookingExtraction


def generate_with_groq(
    prompt: str,
    json_mode: bool = False
) -> str:

    if not settings.GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    client = Groq(
        api_key=settings.GROQ_API_KEY
    )

    try:
        request_data = {
            "model": settings.GROQ_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }

        if json_mode:
            request_data["response_format"] = {
                "type": "json_object"
            }

        response = client.chat.completions.create(
            **request_data
        )

        answer = response.choices[0].message.content

        if not answer:
            raise ValueError("Groq returned an empty response.")

        return answer.strip()

    finally:
        client.close()


def generate_with_gemini(
    prompt: str,
    json_mode: bool = False
) -> str:

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    try:
        config = {}

        if json_mode:
            config["response_mime_type"] = "application/json"

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=config if config else None
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text.strip()

    finally:
        client.close()


def generate_text(
    prompt: str,
    json_mode: bool = False
) -> str:

    if settings.LLM_PROVIDER.lower() == "groq":
        return generate_with_groq(prompt, json_mode)

    elif settings.LLM_PROVIDER.lower() == "gemini":
        return generate_with_gemini(prompt, json_mode)

    else:
        raise ValueError("Unsupported LLM provider.")


def generate_answer(
    question: str,
    context: str
) -> str:

    prompt = f"""
    You are a helpful assistant.

    Answer the user's question using the information
    provided in the context below.

    If the answer is not available in the context,
    clearly say that you could not find the answer
    in the uploaded documents.

    Context:
    {context}

    User question:
    {question}

    Answer:
    """

    return generate_text(prompt)


def extract_booking_details(
    conversation: str
) -> BookingExtraction:

    prompt = f"""
    You are an interview booking assistant.

    Read the conversation and identify whether the user
    wants to schedule an interview.

    Return a JSON object with these fields:
    - booking_requested: true or false
    - name: string or null
    - email: string or null
    - booking_date: string or null
    - booking_time: string or null

    Rules:
    1. Set booking_requested to true only when the user
       expresses an intention to book an interview.
    2. Extract only details explicitly provided by the user.
    3. Never invent missing information.
    4. Use null for missing details.
    5. Consider the previous conversation.

    Conversation:
    {conversation}
    """

    response_text = generate_text(
        prompt,
        json_mode=True
    )

    booking_data = json.loads(response_text)

    return BookingExtraction.model_validate(booking_data)
