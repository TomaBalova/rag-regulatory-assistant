import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter


def extract_text_from_odt(path: str) -> str:
    with zipfile.ZipFile(path) as z:
        xml_bytes = z.read("content.xml")

    root = ET.fromstring(xml_bytes)
    TEXT_NS = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
    parts = []

    for el in root.iter():
        tag = el.tag
        if tag in (TEXT_NS + "p", TEXT_NS + "h"):
            text = "".join(el.itertext())
            if text:
                parts.append(text)

    return "\n".join(parts)

DATE = (
    r"от\s+(?:"
    r"\d{1,2}\s+[А-Яа-яЁёA-Za-z]+\s+\d{4}\s*(?:г\.?|года)"
    r"|"
    r"\d{1,2}[./]\d{1,2}[./]\d{4}\s*(?:г\.?)?"
    r"|"
    r"\d{4}-\d{2}-\d{2}"
    r")"
)

PATTERN_FZ = re.compile(
    rf"Федеральн\w*\s+закон\w*\s+{DATE}\s*(?:№|N|No\.?)\s*(\d+)\s*[-–—]?\s*ФЗ",
    re.IGNORECASE,
)

PATTERN_BANK = re.compile(
    rf"Положени\w*\s+Банка\s+России\s+{DATE}\s*(?:№|N|No\.?)\s*(\d+)\s*[-–—]?\s*П",
    re.IGNORECASE,
)

PATTERN_UKAZ = re.compile(
    rf"Указани\w*\s+Банка\s+России\s+{DATE}\s*(?:№|N|No\.?)\s*(\d+)\s*[-–—]?\s*У",
    re.IGNORECASE,
)

PATTERN_INSTR = re.compile(
    rf"Инструкци\w*\s+Банка\s+России\s+{DATE}\s*(?:№|N|No\.?)\s*(\d+)\s*[-–—]?\s*И",
    re.IGNORECASE,
)

PATTERNS = {
    "ФЗ":      PATTERN_FZ,
    "Положение": PATTERN_BANK,
    "Указание":  PATTERN_UKAZ,
    "Инструкция": PATTERN_INSTR,
}

def normalize(kind: str, number: str) -> str:
    number = number.lstrip("0") or "0"
    return f"{kind}-{number}"

def extract_mentions(text: str) -> list[str]:
    mentions = []
    for kind, rx in PATTERNS.items():
        for m in rx.finditer(text):
            mentions.append(normalize(kind, m.group(1)))
    return mentions

def main():
    text = extract_text_from_odt("data/raw/762p_garant_ed20250617.odt")
    mentions = extract_mentions(text)

    counter = Counter(mentions)

    print(f"Всего упоминаний: {len(mentions)}")
    print(f"Уникальных актов: {len(counter)}\n")
    print("Топ-20 по частоте:")
    print("-" * 40)
    for i, (key, freq) in enumerate(counter.most_common(20), 1):
        print(f"{i:2d}. {key:<20} {freq}")

    return counter.most_common(20)


if __name__ == "__main__":
    main()