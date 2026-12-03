"""Quick check that your API key works. Run with: python check_setup.py"""

import anthropic
from dotenv import load_dotenv

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file

# timeout=15: give up after 15 seconds; max_retries=0: don't automatically try again
client = anthropic.Anthropic(timeout=15, max_retries=0)

print("Calling Claude... (should take a few seconds)")
try:
    reply = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=20,
        messages=[{"role": "user", "content": "Say hi in 3 words."}],
    )
    print("Success! Claude says:", reply.content[0].text)
except anthropic.AuthenticationError:
    print("Your API key was rejected. Re-copy it into .env and save.")
except anthropic.APITimeoutError:
    print("Timed out: your internet connection or a firewall/VPN may be blocking the request.")
except anthropic.APIError as e:
    print("API error:", type(e).__name__, "-", e)
