from pathlib import Path
from pypdf import PdfReader

def load_pdfs(folder="data"):
    pages = []
    for path in Path(folder).glob("*.pdf"):
        reader = PdfReader(path)
        for number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append({"text": text, "source": path.name, "page": number})
    return pages

if __name__ == "__main__":
    pages = load_pdfs()
    print("Pages loaded:", len(pages))
    if pages:
        print(pages[0]["source"], pages[0]["page"])
        print(pages[0]["text"][:500])