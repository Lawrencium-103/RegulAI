import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import gradio as gr
from src.router import route_query
from src.math_agent import math_agent
from src.rag_agent import rag_agent

# ─── Handlers ────────────────────────────────────────────────────────────────

def handle_general_chat(message, history):
    if not message or not message.strip():
        return "", history or []
    try:
        route = route_query(message)
        response = math_agent(message) if route == "math_agent" else rag_agent(message, history)
    except Exception as e:
        response = f"Sorry, an error occurred: {str(e)}. Please try again."
    history = list(history or [])
    history.append({"role": "user", "content": message.strip()})
    history.append({"role": "assistant", "content": response})
    return "", history


def handle_calculator(revenue, tax_type):
    if revenue is None or revenue == 0:
        return "Please enter a revenue amount greater than zero."
    try:
        return math_agent(f"calculate {tax_type.split()[0]} for {revenue} naira")
    except Exception as e:
        return f"Calculation error: {str(e)}"


def handle_policy_generator(policy_type, language):
    if not policy_type:
        return "Please select a policy type."
    try:
        lang_note = "Write in Nigerian Pidgin English." if language == "Nigerian Pidgin English" else "Write in formal English."
        return rag_agent(f"Draft a complete {policy_type} policy for a Nigerian company. {lang_note}")
    except Exception as e:
        return f"Generation error: {str(e)}"


# ─── CSS ─────────────────────────────────────────────────────────────────────

css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');

:root {
    --primary: #0F4C81;
    --primary-light: #1A6BAD;
    --accent: #00C896;
    --bg: #0A0F1E;
    --card: #111827;
    --surface: #1a2235;
    --text: #F0F4FF;
    --muted: #8B9CC8;
    --border: #1E2D4A;
    --r: 12px;
}

body, .gradio-container { background: var(--bg) !important; font-family: 'Inter', sans-serif !important; color: var(--text) !important; }

.header-block {
    background: linear-gradient(135deg, #0F4C81, #0A2A4A 60%, #051525);
    border-radius: 16px; padding: 28px 36px; margin-bottom: 8px;
    border: 1px solid rgba(0,200,150,0.15);
}
.header-block h1 { font-family: 'Space Grotesk', sans-serif; font-size: 1.85rem; font-weight: 700; color: #fff; margin: 0 0 6px 0; }
.header-block p  { color: rgba(200,220,255,0.75); font-size: 0.93rem; margin: 0 0 14px 0; }
.badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,200,150,0.12); border: 1px solid rgba(0,200,150,0.3);
    border-radius: 20px; padding: 4px 14px; font-size: 0.78rem; color: #00C896; font-weight: 500;
}

.stats {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 4px;
}
.sc {
    background: var(--card); border: 1px solid var(--border);
    border-radius: var(--r); padding: 16px 20px; text-align: center;
}
.sc .v { font-family: 'Space Grotesk', sans-serif; font-size: 1.7rem; font-weight: 700; color: var(--accent); display: block; }
.sc .l { font-size: 0.73rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; display: block; margin-top: 4px; }

.disc { font-size: 0.76rem; color: #3D5080; text-align: center; margin-top: 8px; line-height: 1.5; }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0A0F1E; }
::-webkit-scrollbar-thumb { background: #1E2D4A; border-radius: 3px; }
footer { display: none !important; }
"""

header_html = """
<div class="header-block">
  <h1>RegulAI — Compliance Intelligence</h1>
  <p>Your private AI assistant for Nigerian tax law, CBN regulations, and labour compliance.</p>
  <span class="badge">&#9679;&nbsp; 100% Offline &nbsp;|&nbsp; Phi-3 Mini &nbsp;|&nbsp; Data stays on your device</span>
</div>
"""

stats_html = """
<div class="stats">
  <div class="sc"><span class="v">1,225+</span><span class="l">Regulatory Chunks Indexed</span></div>
  <div class="sc"><span class="v">3</span><span class="l">Regulatory Bodies Covered</span></div>
  <div class="sc"><span class="v">0%</span><span class="l">Data Sent to Cloud</span></div>
</div>
"""

# ─── UI ──────────────────────────────────────────────────────────────────────

with gr.Blocks(title="RegulAI — Offline Compliance Intelligence") as demo:

    gr.HTML(header_html)
    gr.HTML(stats_html)

    with gr.Tabs():

        # Tab 1 — Chat
        with gr.Tab("Compliance Chat"):
            chatbot = gr.Chatbot(
                value=[],
                height=430,
                show_label=False,
                placeholder="<div style='text-align:center;color:#3D5080;padding:40px 20px'>"
                            "<p style='font-size:0.95rem'>Ask about VAT, CBN KYC requirements,<br>maternity leave, or any Nigerian compliance question.</p></div>",
            )
            with gr.Row():
                msg = gr.Textbox(
                    placeholder="e.g. What are CBN KYC requirements for Tier 1 accounts?",
                    show_label=False, scale=5, container=False,
                )
                send_btn = gr.Button("Send", variant="primary", scale=1, min_width=80)
            clear_btn = gr.Button("Clear Chat", variant="secondary", size="sm")
            gr.HTML('<p class="disc">RegulAI draws from indexed regulatory documents only. Always verify critical compliance decisions with a qualified Nigerian professional.</p>')

            msg.submit(handle_general_chat, [msg, chatbot], [msg, chatbot])
            send_btn.click(handle_general_chat, [msg, chatbot], [msg, chatbot])
            clear_btn.click(lambda: ([], ""), None, [chatbot, msg], queue=False)

        # Tab 2 — Tax Calculator
        with gr.Tab("Tax Calculator"):
            gr.Markdown("### Nigerian Tax Calculator\nGet an instant breakdown of your VAT liability.")
            with gr.Row():
                with gr.Column():
                    revenue_input = gr.Number(label="Revenue Amount (NGN)", minimum=0)
                    tax_dropdown = gr.Dropdown(["VAT (7.5%)"], label="Tax Type", value="VAT (7.5%)", interactive=True)
                    calc_btn = gr.Button("Calculate", variant="primary")
                with gr.Column():
                    calc_output = gr.Markdown(value="*Enter a revenue amount and click Calculate.*")
            calc_btn.click(handle_calculator, [revenue_input, tax_dropdown], calc_output)

        # Tab 3 — Policy Generator
        with gr.Tab("HR Policy Generator"):
            gr.Markdown("### HR Policy Generator\nGenerate a Nigerian Labour Act-compliant policy draft in seconds.")
            with gr.Row():
                with gr.Column():
                    policy_input = gr.Dropdown(
                        ["Maternity Leave", "Paternity Leave", "Annual Leave", "Termination", "Grievance Procedure"],
                        label="Policy Type", interactive=True
                    )
                    lang_input = gr.Dropdown(
                        ["Formal English", "Nigerian Pidgin English"],
                        label="Language", value="Formal English", interactive=True
                    )
                    gen_btn = gr.Button("Generate Policy", variant="primary")
                with gr.Column(scale=2):
                    policy_output = gr.Textbox(
                        lines=18, label="Generated Policy Draft",
                        placeholder="Your policy draft will appear here. This may take 1–3 minutes."
                    )
            gen_btn.click(handle_policy_generator, [policy_input, lang_input], policy_output)


# ─── Launch ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "="*55)
    print("  RegulAI — Starting Up")
    print("="*55)
    print("  Step 1/2: Loading Phi-3 model into RAM...")
    print("  (This takes 60-120 seconds on first launch)")
    print("-"*55)

    from src.llm_engine import get_llm
    get_llm()

    print("-"*55)
    print("  Step 2/2: Model ready. Launching UI...")
    print("  Open your browser at: http://localhost:7862")
    print("="*55 + "\n")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7862,
        inbrowser=True,
        show_error=True,
        css=css,
    )