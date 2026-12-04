import html
import tempfile
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import gradio as gr
import openai
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from locales import default_argument, init_prompt, system_message_a, system_message_b
from theme import (
    AVATAR_AGENT_A,
    AVATAR_AGENT_B,
    CSS,
    FAVICON,
    FOOTER_HTML,
    HEAD_HTML,
    HEADER_HTML,
    STATIC_DIR,
    THEME_JS,
    build_theme,
    section,
)

Message = dict[str, str]

# The shared transcript is written from Agent A's point of view: Agent B's
# messages are "user" turns and Agent A's are "assistant" turns. Agent B's own
# history is the same transcript with the roles flipped.
AGENT_A_ROLE = "assistant"
AGENT_B_ROLE = "user"
AGENT_NAMES = {AGENT_A_ROLE: "Agent A", AGENT_B_ROLE: "Agent B"}
FLIPPED_ROLES = {AGENT_A_ROLE: AGENT_B_ROLE, AGENT_B_ROLE: AGENT_A_ROLE}


class OpenAISettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="OPENAI_",
        extra="ignore",
    )
    api_key: str = Field(..., min_length=1)
    api_base: str = "https://api.openai.com/v1"


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="LLM_",
        extra="ignore",
    )
    model_name: str = "gpt-4o-mini"
    max_completion_tokens: int = 512
    temperature: float = 0.7


openai_settings = OpenAISettings()
llm_settings = LLMSettings()

llm_client = openai.OpenAI(
    api_key=openai_settings.api_key,
    base_url=openai_settings.api_base,
)


# --------------------------------------------------------------------------- #
# conversation logic
# --------------------------------------------------------------------------- #
def generate_response(messages: list[Message]) -> Iterator[str]:
    """Stream one reply, yielding the accumulated text after every chunk.

    API errors propagate to the caller so the UI can report them.
    """
    stream = llm_client.chat.completions.create(
        messages=messages,
        model=llm_settings.model_name,
        max_tokens=llm_settings.max_completion_tokens,
        temperature=llm_settings.temperature,
        stream=True,
    )

    content = ""
    for chunk in stream:
        # some providers send chunks without choices (e.g. a final usage chunk)
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta.content
        if delta:
            content += delta
            yield content

    if not content:
        yield "(No reply.)"


def agent_a_history(system_msg_a: str, conversation: list[Message]) -> list[Message]:
    return [{"role": "system", "content": system_msg_a}, *conversation]


def agent_b_history(
    system_msg_b: str, argument: str, conversation: list[Message]
) -> list[Message]:
    # Agent B "wrote" the opening message, so it only needs to know the topic;
    # its history starts at Agent A's first reply with the roles flipped.
    context = (
        "Assume you have already started the conversation with Agent A about "
        f"the following argument: {argument} ... You will now receive Agent "
        "A's response and continue the conversation."
    )
    history = [{"role": "system", "content": f"{system_msg_b}\n\n{context}"}]
    history += [
        {"role": FLIPPED_ROLES[m["role"]], "content": m["content"]}
        for m in conversation[1:]
    ]
    return history


def converse(
    system_msg_a: str,
    system_msg_b: str,
    argument: str,
    num_turns: int,
    conversation: list[Message],
) -> Iterator[list[Message]]:
    """Extend `conversation` in place until it holds `num_turns` turns.

    A turn is one message from Agent B followed by Agent A's reply, so the
    finished transcript has 2 * num_turns messages and always ends with Agent
    A. Passing a partial transcript resumes it from its last message.
    """
    if not conversation:
        conversation.append(
            {"role": AGENT_B_ROLE, "content": init_prompt.format(argument=argument)}
        )
    yield conversation

    while len(conversation) < 2 * num_turns:
        # odd positions belong to Agent A, even ones to Agent B
        if len(conversation) % 2 == 1:
            role = AGENT_A_ROLE
            history = agent_a_history(system_msg_a, conversation)
        else:
            role = AGENT_B_ROLE
            history = agent_b_history(system_msg_b, argument, conversation)

        conversation.append({"role": role, "content": ""})
        for partial in generate_response(history):
            conversation[-1]["content"] = partial
            yield conversation


def trim_unfinished(conversation: list[Message]) -> list[Message]:
    """Copy the transcript without trailing empty messages (from a stop)."""
    conversation = [dict(m) for m in conversation]
    while conversation and not conversation[-1]["content"].strip():
        conversation.pop()
    return conversation


def build_transcript(
    conversation: list[Message], system_msg_a: str, system_msg_b: str, argument: str
) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    def quote(text: str) -> str:
        return "\n".join(f"> {line}" for line in text.strip().splitlines())

    parts = [
        "# AI peer conversation",
        (
            f"{timestamp} · model `{llm_settings.model_name}` · "
            f"{len(conversation)} messages"
        ),
        "## Setup",
        f"**Question:** {argument.strip()}",
        f"**Agent A persona**\n\n{quote(system_msg_a)}",
        f"**Agent B persona**\n\n{quote(system_msg_b)}",
        "## Transcript",
    ]
    for message in conversation:
        parts.append(
            f"### {AGENT_NAMES[message['role']]}\n\n{message['content'].strip()}"
        )
    return "\n\n".join(parts) + "\n"


def save_conversation(
    conversation: list[Message], system_msg_a: str, system_msg_b: str, argument: str
) -> str:
    out_dir = Path(tempfile.gettempdir()) / "ai-peer-conversation"
    out_dir.mkdir(exist_ok=True)
    path = out_dir / f"conversation-{datetime.now():%Y%m%d-%H%M%S-%f}.md"
    path.write_text(
        build_transcript(conversation, system_msg_a, system_msg_b, argument),
        encoding="utf-8",
    )
    return str(path)


def status(text: str) -> str:
    return f'<div class="hm-status">{html.escape(text)}</div>'


# --------------------------------------------------------------------------- #
# interface
# --------------------------------------------------------------------------- #
gr.set_static_paths(paths=[STATIC_DIR])

with gr.Blocks(
    theme=build_theme(),
    css=CSS,
    head=HEAD_HTML,
    js=THEME_JS,
    title="AI peer conversation",
) as demo:
    conversation_data = gr.State([])

    gr.HTML(HEADER_HTML)

    with gr.Tabs() as tabs:
        with gr.Tab("01 Setup", id=0):
            with gr.Row(equal_height=False):
                with gr.Column(scale=1):
                    gr.HTML(section("Agent A", "Persona and instructions"))
                    system_msg_a = gr.Textbox(
                        value=system_message_a,
                        placeholder="You are Agent A, an analytical thinker who…",
                        lines=9,
                        max_lines=20,
                        show_label=False,
                        container=False,
                    )
                with gr.Column(scale=1):
                    gr.HTML(section("Agent B", "Persona and instructions"))
                    system_msg_b = gr.Textbox(
                        value=system_message_b,
                        placeholder="You are Agent B, an empathetic interviewer who…",
                        lines=9,
                        max_lines=20,
                        show_label=False,
                        container=False,
                    )

            gr.HTML(section("Topic", "The question they discuss"))
            argument = gr.Textbox(
                value=default_argument,
                placeholder="Free will: are our choices really our own?",
                lines=1,
                show_label=False,
                container=False,
            )

            num_turns = gr.Slider(
                minimum=1,
                maximum=50,
                value=3,
                step=1,
                label="Turns",
                info="One turn is a message from Agent B and Agent A's reply.",
            )

            start_btn = gr.Button("Start conversation", variant="primary", size="lg")

        with gr.Tab("02 Conversation", id=1):
            status_msg = gr.HTML(status("Not started."))

            chatbot = gr.Chatbot(
                type="messages",
                label="Conversation",
                show_label=False,
                height=600,
                elem_classes=["conversation-box"],
                # first avatar is the "user" role (Agent B), second is Agent A
                avatar_images=(AVATAR_AGENT_B, AVATAR_AGENT_A),
                show_copy_button=True,
                placeholder=(
                    "The conversation appears here once you press "
                    "**Start conversation** in Setup."
                ),
            )

            with gr.Column(visible=False) as resume_col:
                gr.HTML(section("Paused", "Edit the last message, then continue"))
                message_edits = gr.Textbox(
                    lines=4,
                    max_lines=16,
                    show_label=False,
                    container=False,
                    placeholder="The last message appears here to edit.",
                )
                resume_btn = gr.Button("Continue conversation", variant="primary")

            with gr.Row():
                stop_btn = gr.Button("Stop", variant="stop")
                save_btn = gr.Button("Save transcript", variant="secondary")

            download_file = gr.File(label="Transcript (Markdown)", visible=False)

    gr.HTML(FOOTER_HTML)

    # ----------------------------------------------------------------------- #
    # event handlers
    # ----------------------------------------------------------------------- #
    run_inputs = [system_msg_a, system_msg_b, argument, num_turns, conversation_data]
    run_outputs = [chatbot, conversation_data, status_msg, start_btn, resume_col]

    def validate_setup(sys_a: str, sys_b: str, arg: str) -> None:
        if not sys_a.strip() or not sys_b.strip():
            raise gr.Error("Give both agents a persona before starting.")
        if not arg.strip():
            raise gr.Error("Add a question for the agents to discuss.")

    def run_conversation(sys_a, sys_b, arg, turns, conversation):
        conversation = trim_unfinished(conversation)
        total = 2 * int(turns)
        try:
            for conv in converse(sys_a, sys_b, arg, int(turns), conversation):
                speaker = AGENT_NAMES[conv[-1]["role"]]
                yield (
                    conv,
                    conv,
                    status(f"Running · message {len(conv)} of {total} · {speaker}"),
                    gr.update(interactive=False),
                    gr.update(visible=False),
                )
        except openai.APIError as error:
            conversation = trim_unfinished(conversation)
            yield (
                conversation,
                conversation,
                status(
                    f"Failed · the model call returned {type(error).__name__}: "
                    f"{getattr(error, 'message', error)}"
                ),
                gr.update(interactive=True),
                gr.update(visible=bool(conversation)),
            )
            return

        yield (
            conversation,
            conversation,
            status(f"Finished · {len(conversation)} messages"),
            gr.update(interactive=True),
            gr.update(visible=False),
        )

    def start(sys_a, sys_b, arg):
        validate_setup(sys_a, sys_b, arg)
        return (
            gr.Tabs(selected=1),
            [],
            [],
            status("Starting…"),
            gr.update(interactive=False),
            gr.update(visible=False),
            gr.update(visible=False, value=None),
        )

    run_event = start_btn.click(
        fn=start,
        inputs=[system_msg_a, system_msg_b, argument],
        outputs=[
            tabs,
            conversation_data,
            chatbot,
            status_msg,
            start_btn,
            resume_col,
            download_file,
        ],
    ).success(fn=run_conversation, inputs=run_inputs, outputs=run_outputs)

    def stop(conversation):
        conversation = trim_unfinished(conversation)
        if not conversation:
            return (
                conversation,
                status("Stopped · nothing to continue"),
                gr.update(interactive=True),
                gr.update(visible=False),
                gr.update(),
            )
        last = conversation[-1]
        return (
            conversation,
            status(f"Stopped · {len(conversation)} messages"),
            gr.update(interactive=True),
            gr.update(visible=True),
            gr.update(
                value=last["content"],
                placeholder=f"Last message, from {AGENT_NAMES[last['role']]}",
            ),
        )

    def resume(conversation, edits):
        conversation = trim_unfinished(conversation)
        if conversation and edits.strip():
            conversation[-1]["content"] = edits.strip()
        return conversation, conversation, gr.update(visible=False)

    resume_event = resume_btn.click(
        fn=resume,
        inputs=[conversation_data, message_edits],
        outputs=[conversation_data, chatbot, resume_col],
    ).then(fn=run_conversation, inputs=run_inputs, outputs=run_outputs)

    stop_btn.click(
        fn=stop,
        inputs=[conversation_data],
        outputs=[conversation_data, status_msg, start_btn, resume_col, message_edits],
        cancels=[run_event, resume_event],
    )

    def save(conversation, sys_a, sys_b, arg):
        conversation = trim_unfinished(conversation)
        if not conversation:
            return gr.update(visible=False), status("Nothing to save yet.")
        path = save_conversation(conversation, sys_a, sys_b, arg)
        return (
            gr.update(visible=True, value=path),
            status(f"Saved · {len(conversation)} messages · {Path(path).name}"),
        )

    save_btn.click(
        fn=save,
        inputs=[conversation_data, system_msg_a, system_msg_b, argument],
        outputs=[download_file, status_msg],
    )


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=16).launch(
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True,
        favicon_path=FAVICON,
    )
