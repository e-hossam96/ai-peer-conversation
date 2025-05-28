import openai
import gradio as gr
from pydantic import Field
from datetime import datetime
from rich import print
from typing_extensions import Iterator, Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from locales import (
    gradio_custom_css,
    gradio_custom_html,
    system_message_a,
    system_message_b,
    init_prompt,
)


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

llm_client = openai.Client(
    api_key=openai_settings.api_key,
    base_url=openai_settings.api_base,
)

is_conv_stopped = False


def generate_response(
    messages: list[dict[Literal["role", "content"], str]],
) -> Iterator[str]:
    try:
        response = llm_client.chat.completions.create(
            messages=messages,
            model=llm_settings.model_name,
            max_tokens=llm_settings.max_completion_tokens,
            temperature=llm_settings.temperature,
            stream=True,
        )

        content = ""
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                chunk_content = chunk.choices[0].delta.content
                content += chunk_content
                yield content
    except (IndexError, AttributeError):
        yield "I don't have an answer for that."


def start_conversation(
    system_msg_a: str,
    system_msg_b: str,
    argument: str,
    num_turns: int = 2,
    conversation: list = [],
) -> Iterator[list[dict[Literal["role", "content"], str]]]:
    # validate inputs
    if not system_msg_a.strip() or not system_msg_b.strip():
        raise ValueError("Both system messages must be provided.")
    if not argument.strip():
        raise ValueError("An argument must be provided.")

    amend_system_msg_b = f"""Assume You have already started the \
conversation with Agent A about the following argument: {argument} ... \
You will now receive Agent A's response and continue the conversation."""

    conversation_a = [{"role": "system", "content": system_msg_a}]
    conversation_b = [
        {"role": "system", "content": f"{system_msg_b}\n\n{amend_system_msg_b}"}
    ]

    if not conversation:
        # initial message from agent B -> sent to agent A
        init_message = init_prompt.format(argument=argument)
        conversation_a.append({"role": "user", "content": init_message})
        conversation.append({"role": "user", "content": init_message})
    else:
        reversed_roles = {"user": "assistant", "assistant": "user"}
        for i, message in enumerate(conversation):
            if i == 0:
                # init message from agent B -> sent to agent A
                conversation_a.append(message)
                continue
            conversation_a.append(message)
            conversation_b.append(
                {"role": reversed_roles[message["role"]], "content": message["content"]}
            )

    yield conversation

    if len(conversation) // 2 < num_turns and len(conversation) % 2 == 0:
        agent_b_response = ""
        conversation.append({"role": "user", "content": agent_b_response})
        for partial_response in generate_response(conversation_b):
            conversation[-1] = {"role": "user", "content": partial_response}
            agent_b_response = partial_response
            yield conversation

        conversation_b.append({"role": "assistant", "content": agent_b_response})
        conversation_a.append({"role": "user", "content": agent_b_response})

    for _ in range(num_turns - len(conversation) // 2 - 1):
        agent_a_response = ""
        conversation.append({"role": "assistant", "content": agent_a_response})
        for partial_response in generate_response(conversation_a):
            conversation[-1] = {"role": "assistant", "content": partial_response}
            agent_a_response = partial_response
            yield conversation

        conversation_a.append({"role": "assistant", "content": agent_a_response})
        conversation_b.append({"role": "user", "content": agent_a_response})

        agent_b_response = ""
        conversation.append({"role": "user", "content": agent_b_response})
        for partial_response in generate_response(conversation_b):
            conversation[-1] = {"role": "user", "content": partial_response}
            agent_b_response = partial_response
            yield conversation

        conversation_b.append({"role": "assistant", "content": agent_b_response})
        conversation_a.append({"role": "user", "content": agent_b_response})

    if len(conversation) % 2 != 0:
        agent_a_response = ""
        conversation.append({"role": "assistant", "content": agent_a_response})
        for partial_response in generate_response(conversation_a):
            conversation[-1] = {"role": "assistant", "content": partial_response}
            agent_a_response = partial_response
            yield conversation
    else:
        agent_a_response = conversation_a[-1]["content"]

    conversation_a.append({"role": "assistant", "content": agent_a_response})
    conversation_b.append({"role": "user", "content": agent_a_response})
    yield conversation


def save_conversation(conversation):
    if not conversation:
        return None, "No conversation to save."

    timestamp = datetime.now()
    filename = f"conversation__{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"

    content = "AI-to-AI Conversation Log\n"
    content += f"Generated on: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
    content += "=" * 50 + "\n\n"

    role_map = {"assistant": "Agent A", "user": "Agent B"}

    for message in conversation:
        to_save_message = message["content"].strip().replace("\n", " ")
        content += f"{role_map[message['role']]}: {to_save_message}\n"

    with open(filename, "w+", encoding="utf-8") as f:
        f.write(content)

    return filename, f"Conversation saved as {filename}"


with gr.Blocks(
    css=gradio_custom_css, title="🤖 AI-to-AI Conversation Interface"
) as demo:
    conversation_data = gr.State([])

    gr.HTML(gradio_custom_html)
    with gr.Tabs() as tabs:
        with gr.TabItem("⚙️ Setup", id=0):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.HTML(
                        (
                            "<h3 style='color: #667eea; margin-bottom: 15px;'>"
                            "🤖 Agent A System Message</h3>"
                        )
                    )
                    system_msg_a = gr.Textbox(
                        placeholder=(
                            "Enter the system message for Agent A "
                            "(e.g., 'You are an analytical assistant...')"
                        ),
                        value=system_message_a,
                        lines=6,
                        label="",
                        elem_classes=["system-input"],
                    )

                with gr.Column(scale=1):
                    gr.HTML(
                        (
                            "<h3 style='color: #764ba2; margin-bottom: 15px;'>"
                            "🤖 Agent B System Message</h3>"
                        )
                    )
                    system_msg_b = gr.Textbox(
                        placeholder=(
                            "Enter the system message for Agent B "
                            "(e.g., 'You are an interviewer...')"
                        ),
                        value=system_message_b,
                        lines=6,
                        label="",
                        elem_classes=["system-input"],
                    )

                    gr.HTML(
                        (
                            "<h3 style='color: #764ba2; margin-bottom: 15px;'>"
                            "🧐 Philosophical Argument</h3>"
                        )
                    )
                    argument = gr.Textbox(
                        placeholder=(
                            "Enter the philosophical argument (e.g., 'AI Ethics...')"
                        ),
                        value=(
                            "AI Ethics: "
                            "Should AI systems be held accountable for their actions?"
                        ),
                        lines=1,
                        label="",
                        elem_classes=["system-input"],
                    )

            with gr.Row():
                with gr.Column(scale=1):
                    num_turns = gr.Slider(
                        minimum=1,
                        maximum=50,
                        value=1,
                        step=1,
                        label="Number of conversation turns",
                        info=("Number of back-and-forth exchanges between agents"),
                    )

            with gr.Row():
                start_btn = gr.Button(
                    "🚀 Start AI-to-AI Conversation",
                    size="lg",
                    elem_classes=["start-button"],
                )

        with gr.TabItem("💬 Conversation", id=1) as conversation_tab:
            gr.HTML(
                (
                    "<h3 style='text-align: center; color: #444; margin-bottom: 20px;'>"
                    "Watch the AI agents converse in real-time</h3>"
                )
            )

            chatbot = gr.Chatbot(
                type="messages",
                label="AI-to-AI Conversation",
                height=600,
                elem_classes=["conversation-box"],
                avatar_images=("static/chatbot1.ico", "static/chatbot2.ico"),
            )

            with gr.Column(visible=False) as edit_conv_col:
                message_edits = gr.Textbox(
                    lines=2,
                    elem_classes=["system-input"],
                    label="Update last message",
                    placeholder="Type your updates here...",
                )
                apply_edits_btn = gr.Button(
                    "💾 Apply Edits", elem_classes=["save-button"]
                )

            with gr.Row():
                stop_btn = gr.Button(
                    "🛑 Stop Conversation", elem_classes=["stop-button"]
                )
                edit_conv_btn = gr.Button(
                    "📝 Edit Conversation", elem_classes=["edit-button"], visible=False
                )
                save_btn = gr.Button(
                    "💾 Save Conversation", elem_classes=["save-button"]
                )

            with gr.Row():
                status_msg = gr.Textbox(label="Status", interactive=False)
                download_file = gr.File(label="Download Conversation", visible=False)

    # event handlers
    def run_conversation(sys_a, sys_b, arg, turns, conversation):
        for conv in start_conversation(sys_a, sys_b, arg, turns, conversation):
            if is_conv_stopped:
                break
            yield gr.update(value=conv), conv, "Conversation running..."

        if is_conv_stopped:
            yield gr.update(value=conv), conv, "Conversation stopped..."
        else:
            yield gr.update(value=conv), conv, "Conversation finished..."

    def start_and_switch_tab():
        global is_conv_stopped
        is_conv_stopped = False
        return (
            gr.update(visible=False),
            gr.Tabs(selected=1),
            [],
            "🚀 Starting conversation...",
        )

    start_btn.click(
        fn=start_and_switch_tab,
        outputs=[edit_conv_btn, tabs, conversation_data, status_msg],
    ).then(
        fn=run_conversation,
        inputs=[system_msg_a, system_msg_b, argument, num_turns, conversation_data],
        outputs=[chatbot, conversation_data, status_msg],
    )

    def stop_conversation():
        global is_conv_stopped
        is_conv_stopped = True
        return gr.update(visible=True)

    stop_btn.click(
        fn=stop_conversation,
        outputs=edit_conv_btn,
    )

    edit_conv_btn.click(
        fn=lambda conv: gr.update(visible=bool(conv)),
        inputs=[conversation_data],
        outputs=edit_conv_col,
    )

    def update_last_message(conversation, edits):
        if not edits.strip():
            raise ValueError("No edits provided.")

        global is_conv_stopped
        is_conv_stopped = False
        conversation[-1]["content"] = edits.strip()
        return conversation, gr.update(visible=False), gr.update(visible=False)

    apply_edits_btn.click(
        fn=update_last_message,
        inputs=[conversation_data, message_edits],
        outputs=[conversation_data, edit_conv_col, edit_conv_btn],
    ).then(
        fn=run_conversation,
        inputs=[system_msg_a, system_msg_b, argument, num_turns, conversation_data],
        outputs=[chatbot, conversation_data, status_msg],
    )

    def handle_save(conversation):
        filename, message = save_conversation(conversation)
        if filename:
            return gr.update(visible=True, value=filename), message
        else:
            return gr.update(visible=False), message

    save_btn.click(
        fn=handle_save, inputs=[conversation_data], outputs=[download_file, status_msg]
    )

# launch the interface
if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, show_error=True)
