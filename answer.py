import re
from dotenv import load_dotenv
load_dotenv(override=True)

from groq import Groq
from rerank import retrieve, docs, metas

client = Groq()

SYSTEM = """You are a due diligence analyst. Answer ONLY using the context chunks provided.
Cite the page number like [Page 286] after each claim.
If the answer is not in the context, say "Not found in the documents."
Do not use outside knowledge. Keep numbers exactly as written, with their year.
State whether figures are consolidated or standalone, and always include the unit (e.g. ₹ crore).
When a table has several columns or dates, check the column header and date before choosing a number. For "total equity at a date", prefer the balance sheet over the statement of changes in equity.
If a figure has similar versions (total vs attributable to owners, standalone vs consolidated), name which one you are giving.
If the question says standalone, use only figures from standalone statements; if it says consolidated, use only consolidated ones. If you only find the other basis, say "Not found in the documents" rather than giving it."""

def rewrite(question):
    reply = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": "Rewrite the question as a short search query using wording likely to appear in an annual report's tables and headings, for example: Key financial ratios Operating margin (%) Standalone Consolidated 2026 2025. Output only the query."},
            {"role": "user", "content": question},
        ],
    )
    return reply.choices[0].message.content.strip()

def answer_with_sources(question):
    results = retrieve(question, top=8, rewritten=rewrite(question))
    context = "\n\n".join(f"[Page {metas[i]['page']}]\n{docs[i]}" for i, _ in results)
    reply = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    ).choices[0].message.content

    def nums(t):
        t = re.sub(r"(\d),\s+(\d)", r"\1,\2", t)
        found = {n.strip(".,") for n in re.findall(r"\d[\d,\.]*", t)}
        return {n for n in found if len(n) >= 3 or "." in n}

    clean = re.sub(r"(?m)^\s*\d+[.)]\s+", "", re.sub(r"Page \d+", "", reply))
    unverified = nums(clean) - nums(context)
    if unverified:
        reply += f"\n\n⚠️ Could not verify these numbers in the source text: {', '.join(sorted(unverified))}"
    sources = [(metas[i]["page"], docs[i]) for i, _ in results]
    return reply, sources

def answer(question):
    return answer_with_sources(question)[0]

def summarize(text):
    reply = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": "Write an executive summary of at most 6 bullet points covering financials, top risks and top growth areas. Use only the findings given. Keep [Page N] citations. Add no new facts."},
            {"role": "user", "content": text},
        ],
    )
    return reply.choices[0].message.content

if __name__ == "__main__":
    print(answer(input("Question: ")))