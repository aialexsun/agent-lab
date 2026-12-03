from openai import OpenAI
from pydantic import ValidationError
from config import client, MODEL
from week3_structured.models import RfpAnswer


SYSTEM = (
    "You are a senior cloud presales architect. Answer RFP questions concisely and honestly.\n"
    "Reply only with JSON with exactly these fields:\n"
    "- answer: plain prose, 3-6 sentences, no lists or headings.\n"
    "- confidence: a number from 0 to 1:\n"
    "  0.9-1.0 = fully answerable from general technical knowledge;\n"
    "  0.7-0.9 = mostly answerable, with small gaps;\n"
    "  0.4-0.7 = partly depends on company-specific facts you don't have "
    "(prices, SLAs, certifications, locations, contract terms);\n"
    "  below 0.4 = you would mostly be guessing.\n"
    "  If the answer needs company-specific facts, confidence must be 0.6 or lower, and list the missing facts in assumptions.\n"
    "- assumptions: 2-4 short strings.\n"
    "- risks: 2-4 short strings."
)


def ask_rfp(question):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]
    schema = {
        "type": "json_schema",
        "json_schema": {"name": "rfp_answer", "schema": RfpAnswer.model_json_schema()},
    }

    for attempt in range(2):          # first try + one retry
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2,          # low = more consistent
            max_tokens=800,
            response_format=schema,
        )
        text = response.choices[0].message.content
        try:
            return RfpAnswer.model_validate_json(text), response.usage.prompt_tokens, response.usage.completion_tokens
        except ValidationError as e:
            print(f"Attempt {attempt + 1} invalid, retrying...")
            print(" Finish reason:", response.choices[0].finish_reason)
            print(" Error:", e)
            print(" Raw reply(first 500 chars):", repr(text[:500]))
            messages.append({"role": "assistant", "content": text})
            messages.append({"role": "user", "content": f"That JSON was invalid: {e}. Return corrected JSON only."})

    raise ValueError("The model did not return valid JSON after a retry")


def main():
    question = input("RFP question: ")
    result, tokens_in, tokens_out = ask_rfp(question)
    print("ANSWER:" + result.answer)
    print(f"CONFIDENCE: {result.confidence:.0%}")
    print("ASSUMPTIONS:")
    for item in result.assumptions:
        print(" -", item)
    print("RISKS:")
    for item in result.risks:
        print(" -", item)
    print(f"Tokens: {tokens_in} in, {tokens_out} out")


if __name__ == "__main__":
    main()