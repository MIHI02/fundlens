"""Stage 1: chat with Claude in your terminal.

Run with: python chat.py
Type a question and press Enter. Type "quit" to exit.
"""

import anthropic
from dotenv import load_dotenv

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file

MODEL = "claude-haiku-5-5"

# The system prompt sets Claude's role for the whole conversation.
# The user never sees it, but it shapes every answer.
SYSTEM_PROMPT = """You are FundLens, an AI analyst for investment documents.
You explain fund reports, filings, and financial terms in plain English.
Keep answers short and concrete. When you use a financial term, define it briefly.
If you are not sure about a number or fact, say so instead of guessing and alays make sure whether you nedd assistance with anythink else."""

client = anthropic.Anthropic()

# The API does not remember anything between calls.
# We keep the whole conversation in this list and send all of it every time.
messages = []

print("FundLens chat. Type 'quit' to exit.\n")

while True:
    question = input("You: ").strip()
    if question.lower() in ("quit", "exit"):
        break
    if not question:
        continue

    messages.append({"role": "user", "content": question})

    try:
        # stream() shows the answer word by word instead of making you wait for all of it.
        with client.beta.messages.stream(
            model=MODEL,
            max_tokens=64000,
            system=SYSTEM_PROMPT,
            messages=messages,
            output_config={"effort": "medium"},  # how hard Claude thinks: low / medium / high
            # If a safety check declines a request, retry it on a backup model automatically.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            print("FundLens: ", end="", flush=True)
            for text in stream.text_stream:
                print(text, end="", flush=True)
            print("\n")
            reply = stream.get_final_message()
    except anthropic.APIConnectionError:
        print("\nNetwork error. Check your internet connection.\n")
        messages.pop()  # forget the question so you can ask again
        continue
    except anthropic.APIStatusError as e:
        print(f"\nAPI error {e.status_code}: {e.message}\n")
        messages.pop()
        continue

    if reply.stop_reason == "refusal":
        print("(Claude declined to answer that one.)\n")
        messages.pop()
        continue

    # Save Claude's full reply so it remembers it next turn.
    messages.append({"role": "assistant", "content": reply.content})

    # Each reply costs tokens: show how many so you get a feel for cost.
    print(f"[tokens: {reply.usage.input_tokens} in, {reply.usage.output_tokens} out]\n")
exit