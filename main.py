#!/usr/bin/env python3
"""Gemini CLI Chatbot.

A multi-turn command-line chatbot that talks to Google's Gemini models
(gemini-2.0-flash) through the OpenAI-compatible API endpoint.

Run:  python3 main.py
"""

import os
import sys

from dotenv import load_dotenv
from openai import (
    OpenAI,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
    OpenAIError,
)

# Gemini's OpenAI-compatible endpoint.
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = (
    "You are a helpful technical assistant. Follow these rules at all times:\n"
    "1. Always respond in clear, concise English.\n"
    "2. Give step-by-step solutions for technical questions.\n"
    "3. Suggest SQL queries when database issues are mentioned.\n"
    "4. Follow ITIL v4 best practices for ITSM topics.\n"
    "5. Keep responses under 300 words unless the user asks for more detail.\n"
    "6. If you are unsure about something, say so clearly."
)

# Commands the user can type during the chat.
HELP_TEXT = (
    "Commands: 'exit' to quit | 'clear' to reset history | "
    "'history' to show message count"
)


def build_client():
    """Load the API key and return a configured OpenAI client for Gemini."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or api_key == "your_gemini_api_key_here":
        print(
            "Error: GEMINI_API_KEY is not set.\n"
            "Edit the .env file and set GEMINI_API_KEY to your real key.\n"
            "Get a free key at: https://aistudio.google.com/apikey"
        )
        sys.exit(1)

    return OpenAI(api_key=api_key, base_url=GEMINI_BASE_URL)


def new_history():
    """Return a fresh conversation history seeded with the system prompt."""
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def print_usage(response):
    """Print token usage for a single response, if the API reported it."""
    usage = getattr(response, "usage", None)
    if usage is None:
        print("[tokens] usage not reported")
        return
    print(
        "[tokens] prompt={} | completion={} | total={}".format(
            usage.prompt_tokens,
            usage.completion_tokens,
            usage.total_tokens,
        )
    )


def api_error_message(exc):
    """Best-effort extraction of the human-readable message from an API error."""
    body = getattr(exc, "body", None)
    if isinstance(body, list) and body:
        body = body[0]
    if isinstance(body, dict):
        err = body.get("error")
        if isinstance(err, dict):
            return err.get("message")
    return None


def chat(client, history):
    """Send the conversation to Gemini and return the assistant's reply text.

    Returns None if the request failed (caller keeps the loop alive).
    """
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=history,
        )
    except AuthenticationError:
        print(
            "Error: Authentication failed. Your GEMINI_API_KEY is invalid or "
            "expired. Check the key in your .env file."
        )
        return None
    except RateLimitError as exc:
        print("Error: Request rejected with a rate-limit/quota error (HTTP 429).")
        detail = api_error_message(exc)
        if detail:
            print("Details from Gemini: {}".format(detail))
        print(
            "Common causes:\n"
            "  - Free-tier rate limit hit (15 req/min, 1500 req/day) -> wait, retry.\n"
            "  - Quota is 0 for this key/project: the free tier may need billing\n"
            "    enabled, or may not be available in your region.\n"
            "    See https://ai.google.dev/gemini-api/docs/rate-limits"
        )
        return None
    except APIConnectionError:
        print(
            "Error: Network problem - could not reach the Gemini API. "
            "Check your internet connection and try again."
        )
        return None
    except APIStatusError as exc:
        print("Error: API returned status {} - {}".format(exc.status_code, exc.message))
        return None
    except OpenAIError as exc:
        print("Error: Unexpected API error - {}".format(exc))
        return None

    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    print("\nBot: {}".format(reply))
    print_usage(response)
    return reply


def main():
    client = build_client()
    history = new_history()

    print("=" * 60)
    print("Gemini CLI Chatbot  (model: {})".format(MODEL))
    print(HELP_TEXT)
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        command = user_input.lower()

        if command == "exit":
            print("Goodbye!")
            break

        if command == "clear":
            history = new_history()
            print("History cleared.")
            continue

        if command == "history":
            # Exclude the system prompt from the user-visible count.
            turns = len(history) - 1
            print("Messages in history (excluding system prompt): {}".format(turns))
            continue

        history.append({"role": "user", "content": user_input})
        reply = chat(client, history)
        if reply is None:
            # Request failed: drop the user message so history stays clean.
            history.pop()


if __name__ == "__main__":
    main()
