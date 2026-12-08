import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config import GROQ_MODEL, require_groq_api_key


def main() -> int:
    try:
        from groq import (
            APIConnectionError,
            APIStatusError,
            AuthenticationError,
            Groq,
            RateLimitError,
        )
    except ImportError as error:
        print(f"Groq SDK is unavailable: {error}")
        return 2

    try:
        client = Groq(api_key=require_groq_api_key())
    except RuntimeError as error:
        print(f"Groq configuration error: {error}")
        return 2

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": "Reply with GROQ_CONNECTION_OK."}],
        )
    except AuthenticationError:
        print("Groq authentication failed. Check that GROQ_API_KEY in .env is valid.")
        return 1
    except APIConnectionError as error:
        print(f"Could not connect to Groq: {error}")
        return 1
    except RateLimitError as error:
        print(f"Groq rate limit reached: {error}")
        return 1
    except APIStatusError as error:
        print(f"Groq API returned HTTP {error.status_code}: {error.message}")
        return 1

    print(f"Connected to Groq using model {GROQ_MODEL}.")
    print("Model response:")
    print(response.choices[0].message.content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
