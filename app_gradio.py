import datetime
from functools import lru_cache
from pathlib import Path
try:
    import spaces
    gpu = spaces.GPU
except ImportError:
    def gpu(f):
        return f

@gpu
def _gpu_ping():
    return "ok"
import gradio as gr
from answer import answer_with_sources

DAILY_LIMIT = 150
usage = {"day": None, "count": 0}

def allowed():
    today = datetime.date.today()
    if usage["day"] != today:
        usage.update(day=today, count=0)
    if usage["count"] >= DAILY_LIMIT:
        return False
    usage["count"] += 1
    return True

@lru_cache(maxsize=300)
def cached(question):
    return answer_with_sources(question)

def ask(question):
    question = question.strip()[:300]
    if not question:
        return "", ""
    key = " ".join(question.lower().split())
    if not cached.cache_info().hits and key not in getattr(ask, "seen", set()):
        if not allowed():
            return "The daily demo limit has been reached. Please try again tomorrow.", ""
    ask.seen = getattr(ask, "seen", set()) | {key}
    try:
        text, sources = cached(key)
    except Exception:
        return "The AI service is busy or unavailable. Please try again in a minute.", ""
    shown = "\n\n".join(f"**Page {p}**\n```\n{t[:600]}\n```" for p, t in sources)
    return text.replace("$", "\\$"), shown

report_file = Path("report.md")
saved_report = report_file.read_text(encoding="utf-8") if report_file.exists() else "No saved report found."

with gr.Blocks(title="Due Diligence Copilot") as demo:
    gr.Markdown(
        "# Due Diligence Copilot\n"
        "Ask about the **Infosys Integrated Annual Report 2025-26**. "
        "Answers cite pages and can be wrong, so check the sources. "
        "This is a demo with a daily question limit."
    )
    q = gr.Textbox(label="Ask a question", placeholder="What was consolidated net profit in 2026?")
    btn = gr.Button("Ask", variant="primary")
    gr.Examples(
        ["What was consolidated net profit in 2026 and 2025?",
         "What was standalone total equity at March 31, 2025?",
         "What are the main risks to the business?"],
        inputs=q,
    )
    out = gr.Markdown()
    with gr.Accordion("Sources", open=False):
        src = gr.Markdown()
    btn.click(ask, q, [out, src])
    q.submit(ask, q, [out, src])
    with gr.Accordion("Sample due diligence report", open=False):
        gr.Markdown(saved_report)

demo.launch()