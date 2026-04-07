"""
A simple agent built with the Anthropic tool runner (beta).

The tool runner handles the agentic loop automatically:
  1. Sends your messages to Claude
  2. Claude calls a tool → the SDK runs your function
  3. The result goes back to Claude
  4. Repeats until Claude is done

Swap out `get_weather` with your own tools.
"""

import anthropic
from anthropic import beta_tool

# ── Client ────────────────────────────────────────────────────────────────────
# Reads ANTHROPIC_API_KEY from the environment.
client = anthropic.Anthropic()


# ── Tool definitions ──────────────────────────────────────────────────────────
# The @beta_tool decorator:
#   • auto-generates the JSON schema from type hints
#   • uses the docstring as the tool description
#   • makes the function usable by the tool runner

@beta_tool
def get_weather(location: str, unit: str = "celsius") -> str:
    """Get the current weather for a location.

    Args:
        location: City and state, e.g. San Francisco, CA.
        unit: Temperature unit — "celsius" or "fahrenheit".
    """
    # Replace this with a real API call (e.g. OpenWeatherMap).
    return f"The weather in {location} is 22°C and sunny."


@beta_tool
def get_time(city: str) -> str:
    """Get the current local time in a city.

    Args:
        city: City name, e.g. Tokyo.
    """
    from datetime import datetime
    # Replace with a real timezone lookup.
    return f"The current time in {city} is {datetime.now().strftime('%H:%M')} (local demo time)."


# ── Agent loop ────────────────────────────────────────────────────────────────
def run_agent(user_message: str) -> None:
    print(f"\nUser: {user_message}\n")

    # tool_runner handles the full agentic loop.
    # Each iteration of the for-loop is one Claude response
    # (either a tool call or the final reply).
    runner = client.beta.messages.tool_runner(
        model="claude-opus-4-6",
        max_tokens=4096,
        tools=[get_weather, get_time],
        messages=[{"role": "user", "content": user_message}],
    )

    for message in runner:
        # Each message is a BetaMessage.
        # Print only the final text response (not intermediate tool calls).
        for block in message.content:
            if block.type == "text":
                print(f"Assistant: {block.text}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    run_agent("What's the weather in Paris, and what time is it there?")
