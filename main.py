import openai
import gradio as gr
from datetime import datetime


OPENAI_API_KEY = "ollama"
OPENAI_API_BASE = "http://localhost:11434/v1"
MODEL_NAME = "llama3.1:8b-instruct-q2_K"

llm_client = openai.Client(
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_API_BASE,
)


def generate_ai_response(messages):
    return (
        llm_client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            max_tokens=512,
            temperature=0.7,
        )
        .choices[0]
        .message.content.strip()
    )


def start_conversation(system_msg_a, system_msg_b, num_turns=2):
    if not system_msg_a.strip() or not system_msg_b.strip():
        raise ValueError("Both system messages must be provided and cannot be empty.")

    conversation_a = [{"role": "system", "content": system_msg_a}]
    conversation_b = [{"role": "system", "content": system_msg_b}]

    # initial messages from agents
    init_message = "Hello, I'd like to have a conversation with you about ai ethics."

    conversation_a.append({"role": "user", "content": init_message})

    conversation = [("Agent B", init_message)]
    yield conversation

    for _ in range(num_turns):
        agent_a_response = generate_ai_response(conversation_a)
        conversation_a.append({"role": "assistant", "content": agent_a_response})
        conversation_b.append({"role": "user", "content": agent_a_response})
        conversation.append(("Agent A", agent_a_response))
        yield conversation

        agent_b_response = generate_ai_response(conversation_b)
        conversation_b.append({"role": "assistant", "content": agent_b_response})
        conversation_a.append({"role": "user", "content": agent_b_response})
        conversation.append(("Agent B", agent_b_response))
        yield conversation


def format_conversation_for_display(conversation):
    formatted = []
    for speaker, message in conversation:
        if speaker == "Agent A":
            formatted.append((None, message))
        elif speaker == "Agent B":
            formatted.append((message, None))
    return formatted


def save_conversation(conversation):
    if not conversation:
        return None, "No conversation to save."

    timestamp = datetime.now()
    filename = f"conversation__{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"

    content = "AI-to-AI Conversation Log\n"
    content += f"Generated on: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
    content += "=" * 50 + "\n\n"

    for speaker, message in conversation:
        to_save_message = message.strip().replace("\n", " ")
        content += f"{speaker}: {to_save_message}\n"

    with open(filename, "w+", encoding="utf-8") as f:
        f.write(content)

    return filename, f"Conversation saved as {filename}"


custom_css = """.gradio-container {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.system-input {
    border-radius: 10px !important;
    border: 2px solid #e1e5e9 !important;
}

.start-button {
    background: linear-gradient(45deg, #667eea 0%, #764ba2 100%) !important;
    border: none !important;
    border-radius: 25px !important;
    color: white !important;
    font-weight: bold !important;
    padding: 15px 30px !important;
    font-size: 16px !important;
    transition: all 0.3s ease !important;
}

.start-button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4) !important;
}

.save-button {
    background: linear-gradient(45deg, #56ab2f 0%, #a8e6cf 100%) !important;
    border: none !important;
    border-radius: 20px !important;
    color: white !important;
    font-weight: bold !important;
}

.conversation-box {
    border-radius: 15px !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
}"""


custom_html = """<div style="text-align: center; padding: 20px;">
    <h1 style="font-size: 2.5em; margin-bottom: 10px;">
        🤖 <span style="
        background: linear-gradient(45deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;">
            AI-to-AI Conversation Interface
        </span>
    </h1>
    <p style="font-size: 1.2em; color: #666; margin-bottom: 30px;">
        Set up system messages for two AI agents and watch them converse!
    </p>
</div>"""


with gr.Blocks(css=custom_css, title="🤖 AI-to-AI Conversation Interface") as demo:
    conversation_data = gr.State([])

    gr.HTML(custom_html)
    with gr.Tabs() as tabs:
        with gr.TabItem("⚙️ Setup & Start Conversation", id=0):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.HTML(
                        "<h3 style='color: #667eea; margin-bottom: 15px;'>🤖 Agent A System Message</h3>"
                    )
                    system_msg_a = gr.Textbox(
                        placeholder="Enter the system message for Agent A (e.g., 'You are an analytical assistant...')",
                        lines=4,
                        label="",
                        elem_classes=["system-input"],
                    )

                with gr.Column(scale=1):
                    gr.HTML(
                        "<h3 style='color: #764ba2; margin-bottom: 15px;'>🤖 Agent B System Message</h3>"
                    )
                    system_msg_b = gr.Textbox(
                        placeholder="Enter the system message for Agent B (e.g., 'You are an interviewer...')",
                        lines=4,
                        label="",
                        elem_classes=["system-input"],
                    )

            with gr.Row():
                with gr.Column(scale=1):
                    num_turns = gr.Slider(
                        minimum=2,
                        maximum=50,
                        value=2,
                        step=1,
                        label="Number of conversation turns",
                        info="How many back-and-forth exchanges between agents",
                    )

            with gr.Row():
                start_btn = gr.Button(
                    "🚀 Start AI-to-AI Conversation",
                    size="lg",
                    elem_classes=["start-button"],
                )

        with gr.TabItem("💬 Live Conversation", id=1) as conversation_tab:
            gr.HTML(
                "<h3 style='text-align: center; color: #444; margin-bottom: 20px;'>Watch the AI agents converse in real-time</h3>"
            )

            chatbot = gr.Chatbot(
                label="AI-to-AI Conversation",
                height=600,
                elem_classes=["conversation-box"],
                avatar_images=("static/chatbot1.ico", "static/chatbot2.ico"),
            )

            with gr.Row():
                save_btn = gr.Button(
                    "💾 Save Conversation", elem_classes=["save-button"]
                )
                download_file = gr.File(label="Download Conversation", visible=False)

            status_msg = gr.Textbox(label="Status", interactive=False)

    # event handlers
    def run_conversation(sys_a, sys_b, turns):
        for conv in start_conversation(sys_a, sys_b, turns):
            formatted = format_conversation_for_display(conv)
            yield formatted, conv

    def start_and_switch_tab(sys_a, sys_b, turns):
        return gr.Tabs(selected=1), [], "🚀 Starting conversation..."

    start_btn.click(
        fn=start_and_switch_tab,
        inputs=[system_msg_a, system_msg_b, num_turns],
        outputs=[tabs, conversation_data, status_msg],
    ).then(
        fn=run_conversation,
        inputs=[system_msg_a, system_msg_b, num_turns],
        outputs=[chatbot, conversation_data],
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
