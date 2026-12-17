
import json

import redis

from app.core.config import settings


# Connect to Redis Cloud
redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True
)


def save_message(
    session_id: str,
    role: str,
    content: str
) -> None:

    # Store the message as JSON
    message = {
        "role": role,
        "content": content
    }

    # Save the message in the conversation history
    chat_key = f"chat:{session_id}"

    redis_client.rpush(
        chat_key,
        json.dumps(message)
    )

    # Keep only the latest 20 messages
    redis_client.ltrim(chat_key, -20, -1)

    # Delete inactive chat history after 24 hours
    redis_client.expire(chat_key, 86400)


def get_chat_history(
    session_id: str
) -> list[dict]:

    chat_key = f"chat:{session_id}"

    # Retrieve all messages for this conversation
    messages = redis_client.lrange(
        chat_key,
        0,
        -1
    )

    # Convert stored JSON messages back into dictionaries
    chat_history = [
        json.loads(message)
        for message in messages
    ]

    return chat_history
