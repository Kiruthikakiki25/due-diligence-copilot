import time
from answer import answer
from rerank import retrieve, metas,docs
from answer import answer, rewrite 

TESTS = [
    ("What were the consolidated operating margin figures for 2026 and 2025?", "20.3", 81),
    ("What was consolidated total equity at March 31, 2026?", "93,297", 286),
    ("What was standalone total equity at March 31, 2026?", "80,874", 208),
    ("Who won the 2026 football world cup?", "Not found", None),
]

for question, expected, page in TESTS:
    results = retrieve(question, top=8, rewritten=rewrite(question))
    pages = [metas[i]["page"] for i, _ in results]
    texts = " ".join(docs[i] for i, _ in results)
    reply = answer(question)
    retrieval_ok = expected == "Not found" or expected in texts
    answer_ok = expected.lower() in reply.lower()
    print(f"\nQ: {question}")
    print(f"  retrieval: {'PASS' if retrieval_ok else 'FAIL'} (pages {pages})")
    print(f"  answer:    {'PASS' if answer_ok else 'FAIL'}")
    print(f"  reply: {reply[:200]}")
    time.sleep(3)