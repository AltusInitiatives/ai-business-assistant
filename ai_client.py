import anthropic
from openai import OpenAI
from dotenv import load_dotenv
import time

load_dotenv()
client1 = OpenAI()
client2 = anthropic.Anthropic()

COSTS = {
    "gpt-4o":                    {"input": 2.50,  "output": 10.00},
    "gpt-4o-mini":               {"input": 0.15,  "output": 0.60},
    "claude-sonnet-4-6":         {"input": 3.00,  "output": 15.00},
    "claude-haiku-4-5-20251001": {"input": 0.80,  "output": 4.00},
}

def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    rates = COSTS[model]
    return (input_tokens / 1_000_000 * rates["input"]) + \
           (output_tokens / 1_000_000 * rates["output"])

def chat_openai(prompt, system, model) -> dict:
    # OpenAI call — return standardized dict
    start = time.time()
    response = client1.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ]
    )
    elapsed = time.time() - start
    cost = calculate_cost(model, response.usage.prompt_tokens, response.usage.completion_tokens)

    return {
        "response": response.choices[0].message.content,
        "provider": "openai",
        "model": model,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "cost": cost,
        "time": elapsed
    }

def chat_anthropic(prompt, system, model) -> dict:
    start = time.time()
    response = client2.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )
    elapsed = time.time() - start
    cost = calculate_cost(model, response.usage.input_tokens, response.usage.output_tokens)

    return {
        "response": response.content[0].text,
        "provider": "anthropic",
        "model": model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cost": cost,
        "time": elapsed
    }

def chat(prompt, system="You are a helpful assistant.", provider="openai", model=None) -> dict:
    if model is None:
        model = "gpt-4o-mini" if provider == "openai" else "claude-haiku-4-5-20251001"
    if provider == "openai":
        return chat_openai(prompt, system, model)
    elif provider == "anthropic":
        return chat_anthropic(prompt, system, model)
    else:
        raise ValueError(f"Unknown provider: {provider}")

if __name__ == "__main__":
    for provider in ["openai", "anthropic"]:
        result = chat(
            prompt="Explain what an API is in one sentence.",
            provider=provider
        )
        print(f"\nProvider:  {result['provider']}")
        print(f"Model:     {result['model']}")
        print(f"Response:  {result['response']}")
        print(f"Tokens:    {result['input_tokens']} in / {result['output_tokens']} out")
        print(f"Cost:      ${result['cost']:.8f}")
        print(f"Time:      {result['time']}")