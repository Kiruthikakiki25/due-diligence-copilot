from sentence_transformers import CrossEncoder
from hybrid import hybrid, docs, metas

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cpu")

def retrieve(question, top=5, rewritten=None):
    candidates = hybrid(question, k=30)
    if rewritten:
        candidates += [i for i in hybrid(rewritten, k=30) if i not in candidates]
    scores = reranker.predict([(question, docs[i]) for i in candidates])
    ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
    return ranked[:top]

if __name__ == "__main__":
    for i, score in retrieve(input("Question: ")):
        print(f"\nPage {metas[i]['page']} | score {score:.2f}")
        print(docs[i][:150])