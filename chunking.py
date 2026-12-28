import re
from ingest import load_pdfs


def chunk_pages(pages, size=1000, overlap=200):
    chunks = []
    for p in pages:
        current = []
        for line in p["text"].split("\n"):
            if current and len("\n".join(current + [line])) > size:
                chunks.append({**p, "text": "\n".join(current)})
                tail = []
                for old in reversed(current):
                    if len("\n".join([old] + tail)) > overlap:
                        break
                    tail.insert(0, old)
                current = tail
            current.append(line)
        if current:
            chunks.append({**p, "text": "\n".join(current)})
    return chunks

def add_headers(chunks):
    headers = {}
    for c in chunks:
        key = (c["source"], c["page"])
        lines = c["text"].split("\n")
        for i, line in enumerate(lines):
            if line.startswith("Particulars"):
                headers[key] = "\n".join(lines[i:i+2])
                break
        else:
            digits = sum(ch.isdigit() for ch in c["text"])
            if key in headers and digits / max(len(c["text"]), 1) > 0.12:
                c["text"] = headers[key] + "\n" + c["text"]
    return chunks

def label_basis(chunks):
    pages = {}
    for c in chunks:
        pages.setdefault((c["source"], c["page"]), []).append(c["text"])
    labels = {}
    for key, texts in pages.items():
        m = re.search(r"(Standalone|Consolidated)\s+(Balance Sheet|Statements? of|Notes)", " ".join(texts))
        if m:
            labels[key] = m.group(1)
    for c in chunks:
        k = (c["source"], c["page"])
        if k in labels:
            c["text"] = f"[{labels[k]} financial statements]\n" + c["text"]
    return chunks

if __name__ == "__main__":
    chunks = add_headers(chunk_pages(load_pdfs()))
    print("Chunks:", len(chunks))
    for c in [c for c in chunks if c["page"] == 208]:
        print("\n----- NEW CHUNK -----")
        print(c["text"])