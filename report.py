from answer import answer, summarize

FINANCIAL = [
    "What was consolidated total equity at March 31, 2026 and 2025?",
    "What was consolidated revenue for 2026 and 2025?",
    "What was consolidated net profit for 2026 and 2025?",
    "What were the operating margin (%) figures, standalone and consolidated, for 2026 and 2025 in the key financial ratios table?",
]

SECTIONS = {
    "Key Risks": "What are the main risks to the business, including cybersecurity, talent, AI disruption, geopolitical and regulatory risks?",
    "Growth Opportunities": "What are the company's main growth opportunities and strategic priorities, including AI, new markets and large deals?",
}

def build_report():
    print("Working on: Financial Performance")
    fin = "\n\n".join(f"- {answer(q)}" for q in FINANCIAL)
    parts = [f"## Financial Performance\n\n{fin}"]
    for title, question in SECTIONS.items():
        print("Working on:", title)
        parts.append(f"## {title}\n\n{answer(question)}")
    body = "\n\n".join(parts)
    summary = summarize(body)
    return f"# Due Diligence Report\n\n## Executive Summary\n\n{summary}\n\n{body}"

if __name__ == "__main__":
    report = build_report()
    with open("report.md", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)