
from google import genai

from app.core.config import settings


MODEL_NAME = "gemini-3.8-flash"


def generate_answer(
    question: str,
    context: str
) -> str:

    # Check whether the Gemini API key is configured
    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    # Create a Gemini client
    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    try:
        # Prepare the prompt using retrieved document information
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

        # Generate a response using Gemini
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text.strip()

    finally:
        # Close the Gemini connection
        client.close()
