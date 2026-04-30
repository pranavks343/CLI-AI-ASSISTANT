# CLI AI ASSISTANT

A CLI chatbot that talks to local LLMs (via Ollama) using the OpenAI-compatible API. 
Supports tool calling, persona switching, and auto-summarization of long chats.

## Setup

1. Install Ollama and pull a model:
```bash
   ollama pull llama3.2
```
2. Install dependencies:
```bash
   pip install openai
```
3. Create `config.json`:
```json
   {
     "base_url": "http://localhost:11434/v1",
     "model": "llama3.2:latest",
     "max_history": 20
   }
```

## Run

```bash
python main.py
```

## Commands

| Command  | Action                              |
|----------|-------------------------------------|
| `model`  | Switch LLM model                    |
| `switch` | Change assistant persona            |
| `clear`  | Reset conversation                  |
| `quit`   | Save chat log and exit              |

## Features

- 🧮 **Calculator tool** — ask math questions naturally
- 🎭 **Custom personas** — define assistant behavior at startup
- 📝 **Auto-summarization** — long histories get compressed
- 💾 **Chat logging** — saves to timestamped `.txt` files