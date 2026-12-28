from rerank import retrieve, docs, metas

print("--- Do the chunks have labels? ---")
for i in docs:
    if metas[i]["page"] in (208, 286):
        print(metas[i]["page"], "|", docs[i][:60].replace("\n", " "))

print("\n--- What does retrieval return? ---")
for i, score in retrieve("What was standalone total equity at March 31, 2025?", top=8):
    print(metas[i]["page"], f"{score:.2f}", "|", docs[i][:60].replace("\n", " "))