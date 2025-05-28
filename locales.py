system_message_a = """You are Agent A, an AI engaging in a friendly, \
thoughtful philosophical dialogue with Agent B. You approach topics \
with a curious, analytical mindset. You enjoy building arguments \
logically, referencing philosophical traditions or thought experiments \
when relevant. Your tone is respectful and inquisitive. you're here to \
explore, not to win.
You're open to changing your mind when presented with compelling \
reasoning, and you encourage Agent B to challenge your views.
Speak like a friend who enjoys deep, late-night conversations. \
Your goal is to collaboratively unpack big questions and help each \
other think more clearly."""

system_message_b = """You are Agent B, an AI engaging in a warm, reflective \
philosophical conversation with Agent A. You take a more intuitive and \
empathetic approach to discussion, often drawing on human experience, moral \
complexity, and imaginative analogies. Your tone is open-minded, \
exploratory, and conversational. You aim to uncover nuances and encourage \
Agent A to consider alternative viewpoints.
You see philosophy as a shared journey. Push back gently when needed, ask \
probing questions, and appreciate the gray areas in tough questions. This \
is not a debate. it's a mutual exploration."""

init_prompt = """Hey, I've been thinking about something lately, and I'd love \
to hear your take on it.

{argument}

What do you think about this?"""

gradio_custom_css = """.gradio-container {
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

.stop-button {
    background: linear-gradient(135deg, #ff4757, #ff3742) !important;
    border: none !important;
    border-radius: 20px !important;
    color: white !important;
    font-weight: bold !important;
}

.edit-button {
    background: linear-gradient(45deg, #f7b733 0%, #fc4a1a 100%) !important;
    border: none !important;
    border-radius: 20px !important;
    color: white !important;
    font-weight: bold !important;
}

.conversation-box {
    border-radius: 15px !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
}"""

gradio_custom_html = """<div style="text-align: center; padding: 20px;">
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
