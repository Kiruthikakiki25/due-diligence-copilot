import re
from rank_bm25 import BM25Okapi
from search import collection, search

data = collection.get()
docs = dict(zip(data["ids"], data["documents"]))
metas = dict(zip(data["ids"], data["metadatas"]))
ids = list(docs)

def tokens(text):
    return re.findall(r"\w+", text.lower())

bm25 = BM25Okapi([tokens(docs[i]) for i in ids])

def hybrid(question, k=10):
    semantic = search(question, 50)["ids"][0]
    scores = bm25.get_scores(tokens(question))
    keyword = [ids[i] for i in scores.argsort()[::-1][:50]]

    fused = {}
    for ranking in (semantic, keyword):
        for rank, i in enumerate(ranking, start=1):
            fused[i] = fused.get(i, 0) + 1 / (60 + rank)
    return sorted(fused, key=fused.get, reverse=True)[:k]

if __name__ == "__main__":
    for i in hybrid(input("Question: ")):
        print(f"\nPage {metas[i]['page']}")
        print(docs[i][:150])