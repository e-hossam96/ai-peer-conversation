---
title: AI Peer Conversation
emoji: 💬
colorFrom: red
colorTo: red
sdk: gradio
sdk_version: 5.31.0
python_version: "3.12"
app_file: main.py
pinned: false
license: mit
thumbnail: >-
  https://huggingface.co/spaces/e-hossam96/ai-peer-conversation/resolve/main/static/thumbnail.png
short_description: Two language models discuss one question, turn by turn.
---

# AI peer conversation

Give two language models their own personas and one question to discuss.
The exchange streams in turn by turn. You can stop it at any point, rewrite the
last message, and let the agents continue from there.

## How it works

- **Agent B** opens with the question; **Agent A** replies. One turn is a
  message from Agent B followed by Agent A's reply, so `n` turns produce
  `2n` messages.
- Each agent sees the same transcript from its own side: Agent B's messages are
  "user" turns for Agent A, and the roles are flipped for Agent B.
- **Stop** halts the run. Edit the last message if you like, then
  **Continue conversation** resumes from it. Raising **Turns** in Setup before
  continuing extends a finished conversation.
- **Save transcript** downloads a Markdown file with the setup and every
  message.

## Configuration

Set these as Space secrets or in a local `.env` file:

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | required | Key for any OpenAI-compatible API |
| `OPENAI_API_BASE` | `https://api.openai.com/v1` | API base URL |
| `LLM_MODEL_NAME` | `gpt-4o-mini` | Model both agents use |
| `LLM_MAX_COMPLETION_TOKENS` | `512` | Max tokens per message |
| `LLM_TEMPERATURE` | `0.7` | Sampling temperature |

## Run locally

```bash
uv sync
uv run main.py
```

Then open http://localhost:7860.

## Files

- `main.py`: conversation logic and the Gradio interface.
- `locales.py`: default personas, opening prompt and question.
- `theme.py`: brand theme (colours, type, header and footer).
- `static/`: fonts, agent avatars, favicon and app icon.
