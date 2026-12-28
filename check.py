from ingest import load_pdfs

for p in load_pdfs():
    if "balance sheet" in p["text"].lower() and "total equity" in p["text"].lower():
        print("PAGE", p["page"])
        print(p["text"][:2000])
        break