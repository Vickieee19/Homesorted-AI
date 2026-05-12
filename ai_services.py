import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# TEXT AI CLIENT
text_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# VISION AI CLIENT
vision_client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY")
)


# -----------------------------
# SAFE JSON PARSER
# -----------------------------

def parse_json_response(raw_text):

    raw_text = raw_text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.replace("```json", "")
        raw_text = raw_text.replace("```", "")
        raw_text = raw_text.strip()

    return json.loads(raw_text)


# -----------------------------
# TEXT AI
# -----------------------------

def run_text_ai(prompt):

    completion = text_client.chat.completions.create(

        model="openai/gpt-oss-120b:free",

        messages=[
            {
                "role": "system",
                "content": "You are an expert Indian repair estimation AI."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return parse_json_response(
        completion.choices[0].message.content
    )


# -----------------------------
# VISION AI
# -----------------------------

def run_vision_ai(prompt, image_url):

    completion = vision_client.chat.completions.create(

        model="meta-llama/llama-4-scout-17b-16e-instruct",

        messages=[
            {
                "role": "system",
                "content": "You are an expert electronics repair vision AI."
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ]
    )

    return parse_json_response(
        completion.choices[0].message.content
    )