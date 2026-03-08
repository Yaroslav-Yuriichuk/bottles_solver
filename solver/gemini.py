import mimetypes

from google import genai
from google.genai import types, Client
from google.genai.types import Part

SUPPORTED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif", "image/heic", "image/heif"}


def query_gemini(image_path: str, system_prompt: str, api_key: str = None, model: str = "gemini-2.0-flash") -> str:
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY environment variable is not set")

    mime_type, _ = mimetypes.guess_type(image_path)

    if mime_type not in SUPPORTED_MIME_TYPES:
        raise ValueError(f"Unsupported image type '{mime_type}' for file '{image_path}'. "
                         f"Supported types: {', '.join(sorted(SUPPORTED_MIME_TYPES))}")

    with open(image_path, "rb") as f:
        image_data = f.read()

    client: Client = genai.Client(api_key=api_key)

    image_part: Part = types.Part.from_bytes(data=image_data, mime_type=mime_type)

    response = client.models.generate_content(
        model=model,
        contents=[image_part],
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
        ),
    )

    return response.text
