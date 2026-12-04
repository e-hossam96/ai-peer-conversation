---
title: AI Peer Conversation
emoji: 🟧
colorFrom: red
colorTo: red
sdk: gradio
sdk_version: 5.31.0
python_version: "3.12"
app_file: main.py
fullWidth: true
pinned: false
license: mit
short_description: Two language models discuss one question, turn by turn.
thumbnail: >-
  https://huggingface.co/spaces/e-hossam96/ai-peer-conversation/resolve/main/static/thumbnail.png
tags:
  - llm
  - multi-agent
  - dialogue
  - gradio
  - openai-compatible
---

# AI peer conversation

Two language models, two personas, one question. I built this to watch how
agents reason with each other when neither one is the user: give each a
persona, set a topic, and the exchange streams in turn by turn. Stop it at any
message, rewrite the last one and let them carry on from your version.

Live demo: [huggingface.co/spaces/e-hossam96/ai-peer-conversation](https://huggingface.co/spaces/e-hossam96/ai-peer-conversation)

## How it works

- **01 Setup.** Write a persona for Agent A and Agent B, and the question they
  discuss. The defaults are an analytical philosopher (A) and an intuitive,
  empathetic one (B) talking about AI accountability.
- **Turns.** One turn is a message from Agent B followed by Agent A's reply, so
  `n` turns produce `2n` messages. The slider runs from 1 to 50; the default is 3.
- **Shared transcript, flipped roles.** Both agents read the same transcript.
  Agent B's messages are `user` turns for Agent A, and the roles are swapped for
  Agent B, so each model sees itself as the assistant.
- **02 Conversation.** Messages stream in as they are generated. **Stop** halts
  the run; edit the last message if you like, then **Continue conversation**
  resumes from it. Raise **Turns** in Setup before continuing to extend a
  finished conversation.
- **Save transcript** downloads a Markdown file with both personas, the
  question and every message.

## Configuration

The app talks to any OpenAI-compatible API. Set these as Space secrets or in a
local `.env` file:

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | required | API key |
| `OPENAI_API_BASE` | `https://api.openai.com/v1` | API base URL |
| `LLM_MODEL_NAME` | `gpt-4o-mini` | Model both agents use |
| `LLM_MAX_COMPLETION_TOKENS` | `512` | Max tokens per message |
| `LLM_TEMPERATURE` | `0.7` | Sampling temperature |

## Run locally

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run main.py
```

Then open `http://localhost:7860`.

## Files

| Path | Contents |
|---|---|
| `main.py` | Conversation logic and the Gradio interface |
| `locales.py` | Default personas, opening prompt and question |
| `theme.py` | Brand theme: colours, type, header and footer |
| `static/` | Fonts, agent avatars, favicon, app icon and thumbnail |

## License

MIT.

---

Hossam Mostafa · [hossammostafa.ai](https://hossammostafa.ai) · AI engineering, measured.
