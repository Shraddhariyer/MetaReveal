from PyPDF2 import PdfReader
import re

SUSPICIOUS_KEYWORDS = [
    "password", "login", "verify", "bank", "account",
    "urgent", "click", "update", "security", "confirm"
]


# 🔗 Extract URLs from raw text
def extract_urls(text):
    url_pattern = r'https?://[^\s]+'
    return re.findall(url_pattern, text)


# 🧠 Simple summary generator
def generate_summary(text):
    sentences = text.split(".")
    summary = ".".join(sentences[:3])
    return summary.strip()


def extract_pdf_metadata(filepath):
    try:
        reader = PdfReader(filepath)
        info = reader.metadata

        metadata = {}
        text_content = ""
        links = []
        keyword_hits = []

        # 📄 Metadata extraction
        if info:
            for key, value in info.items():
                clean_key = key.replace("/", "")
                metadata[clean_key] = str(value)

        # 📄 Extract text + links
        for page in reader.pages:
            try:
                text = page.extract_text()
                if text:
                    text_content += text + "\n"

                # 🔗 Extract links from annotations
                if "/Annots" in page:
                    for annot in page["/Annots"]:
                        try:
                            obj = annot.get_object()
                            if "/A" in obj and "/URI" in obj["/A"]:
                                links.append(obj["/A"]["/URI"])
                        except:
                            continue

            except:
                continue

        # 🔗 ALSO extract URLs from text
        text_urls = extract_urls(text_content)
        links.extend(text_urls)

        # Remove duplicates
        links = list(set(links))

        # 🔍 Keyword detection
        lower_text = text_content.lower()
        for word in SUSPICIOUS_KEYWORDS:
            if word in lower_text:
                keyword_hits.append(word)

        # Remove duplicates
        keyword_hits = list(set(keyword_hits))

        # 🧠 Add analysis results
        metadata["Extracted Text Length"] = len(text_content)

        if links:
            metadata["URLs Found"] = links

        if keyword_hits:
            metadata["Suspicious Keywords"] = keyword_hits

        # 🧠 Add summary
        if text_content.strip():
            metadata["Summary"] = generate_summary(text_content)

        return metadata

    except Exception as e:
        return {"error": str(e)}