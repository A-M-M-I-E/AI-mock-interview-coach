import os


def has_api_key():
    return os.getenv("OPENROUTER_API_KEY") is not None


def call_llm(system_prompt, user_prompt):
    if not has_api_key():
        raise RuntimeError("OPENROUTER_API_KEY is not set. Run in local mode or set an API key.")

    from openai import OpenAI

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )

    return response.choices[0].message.content
