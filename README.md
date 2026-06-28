# Gemini CLI Chatbot

A simple multi-turn command-line chatbot powered by Google's **Gemini**
(`gemini-2.5-flash`) model, accessed through the OpenAI-compatible API endpoint.

> Note: the model is set by the `MODEL` constant in `main.py`. It uses
> `gemini-2.5-flash` because that model has free-tier quota on this account;
> `gemini-2.0-flash` returned a `limit: 0` quota error. Change `MODEL` if you
> enable billing or want a different model.

## Features

- Multi-turn conversation with full history
- Custom system prompt (concise English, step-by-step answers, SQL suggestions,
  ITIL v4 best practices, 300-word limit, honest "I'm unsure" responses)
- In-chat commands: `exit`, `clear`, `history`
- Token usage printed after every response
- Graceful handling of invalid key, network, and rate-limit errors

## 1. Get a free Gemini API key

1. Go to **https://aistudio.google.com/apikey**
2. Sign in with your Google account.
3. Click **Create API key** and copy the generated key.

The Gemini API has a **free tier** — no billing required to get started.

## 2. Set your API key

Open the `.env` file in this folder and replace the placeholder with your key:

```
GEMINI_API_KEY=your_real_key_here
```

> Keep `.env` private — never commit it to a public repository.

## 3. Install dependencies

This project uses a local virtual environment (`venv/`) because Ubuntu 24.04
blocks system-wide pip installs (PEP 668).

```bash
# Activate the virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

If you don't have a `venv/` yet, create one first:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 4. Run the chatbot

```bash
python3 main.py
```

You should see a prompt:

```
You:
```

Type your message and press Enter. Use these commands any time:

| Command   | Action                                  |
|-----------|-----------------------------------------|
| `exit`    | Quit the chatbot                        |
| `clear`   | Reset the conversation history          |
| `history` | Show how many messages are in history   |

## Free tier limits

| Limit              | Value           |
|--------------------|-----------------|
| Requests per minute| **15 RPM**      |
| Requests per day   | **1500 / day**  |

If you hit a rate limit, wait a moment before sending the next message.

## Project structure

```
gemini_chat/
├── .env              # Your API key (do not share)
├── requirements.txt  # Python dependencies
├── main.py           # The chatbot
└── README.md         # This file
```
