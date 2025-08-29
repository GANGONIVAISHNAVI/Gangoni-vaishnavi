#FAIL CODE

# import re 
# from transformers import pipeline
# from pypdf import PdfReader

# # Load once (local, free)
# NER = pipeline("token-classification", model="dslim/bert-base-NER", aggregation_strategy="simple")

# # Regex for drug + dosage + unit + frequency
# DRUG_LINE = re.compile(
#     r"(?P<name>[A-Za-z][A-Za-z\-\s]{1,50})\s*(?P<dose>\d+\.?\d*)?\s*(?P<unit>mg|g|mcg|ml|IU)?\s*(?P<freq>(once|twice|thrice|daily|every\s+\d+\s*(h|hours))?)",
#     re.IGNORECASE
# )

# def clean_text(raw: str) -> str:
#     """Pre-clean raw text from PDF or user input to avoid broken drug names"""
#     text = raw.replace("\n", " ")  # normalize newlines
#     text = re.sub(r"[,\.;:]+", " ", text)  # replace punctuation with space
#     text = re.sub(r"\s*##\s*", "", text)  # remove broken hashes
#     text = re.sub(r"\s{2,}", " ", text)  # collapse multiple spaces
#     # Fix split words like "War f arin" → "Warfarin"
#     text = re.sub(r"\b([A-Z]{2,})\s+([a-z]+)", r"\1\2", text)
#     return text.strip()

# def extract_text_from_pdf(file_path: str) -> str:
#     try:
#         reader = PdfReader(file_path)
#         raw = "\n".join(page.extract_text() or "" for page in reader.pages)
#         return clean_text(raw)
#     except Exception:
#         return ""

# def extract_drug_items(raw_text: str):
#     text = clean_text(raw_text)

#     items = []
#     for m in DRUG_LINE.finditer(text):
#         name = m.group("name").strip(" .,:;")  # strip punctuation
#         dose = m.group("dose") or ""
#         unit = m.group("unit") or ""
#         freq = (m.group("freq") or "").strip()

#         # Normalize capitalization
#         name = " ".join([w.capitalize() for w in name.split()])

#         items.append({
#             "drug_name": name,
#             "dosage": (dose + (unit and (' ' + unit) or "")),
#             "frequency": freq,
#             "duration": ""
#         })

#     # Fallback via NER to capture missed names
#     ents = NER(text)
#     druglike = set()
#     for e in ents:
#         word = e["word"].strip(" .,:;")
#         if e["entity_group"] in {"ORG", "MISC", "PER"} and len(word) > 2:
#             druglike.add(word)

#     for d in druglike:
#         if not any(d.lower() == it["drug_name"].lower() for it in items):
#             items.append({"drug_name": d, "dosage": "", "frequency": "", "duration": ""})

#     # Deduplicate by drug name
#     dedup = {}
#     for it in items:
#         dedup[it["drug_name"].lower()] = it

#     return list(dedup.values())

#FAIL

# import re 
# from transformers import pipeline
# from pypdf import PdfReader

# # Load once (local, free)
# NER = pipeline("token-classification", model="dslim/bert-base-NER", aggregation_strategy="simple")

# # Regex for drug + dosage + unit + frequency (stops at comma/period/newline)
# DRUG_LINE = re.compile(
#     r"(?P<name>[A-Za-z][A-Za-z\-\s]{1,50})\s*(?P<dose>\d+\.?\d*)?\s*(?P<unit>mg|g|mcg|ml|IU)?\s*(?P<freq>(once|twice|thrice|daily|every\s+\d+\s*(h|hours)|take\s+\w+\s+times\s+daily)?)",
#     re.IGNORECASE
# )

# def clean_text(raw: str) -> str:
#     """Clean text to avoid broken drug names."""
#     text = raw.replace("\n", " ")  # remove line breaks
#     text = text.replace(",", " , ")  # keep commas as separators
#     text = re.sub(r"[\.\;]", " . ", text)  # treat . and ; as separators
#     text = re.sub(r"\s{2,}", " ", text)  # collapse multiple spaces
#     text = re.sub(r"\s*##\s*", "", text)  # remove broken hashes
#     return text.strip()

# def extract_text_from_pdf(file_path: str) -> str:
#     try:
#         reader = PdfReader(file_path)
#         raw = "\n".join(page.extract_text() or "" for page in reader.pages)
#         return clean_text(raw)
#     except Exception:
#         return ""

# def extract_drug_items(raw_text: str):
#     text = clean_text(raw_text)

#     items = []
#     for m in DRUG_LINE.finditer(text):
#         name = m.group("name").strip()
#         dose = m.group("dose") or ""
#         unit = m.group("unit") or ""
#         freq = (m.group("freq") or "").strip()

#         # Normalize capitalization
#         name = " ".join([w.capitalize() for w in name.split()])

#         items.append({
#             "drug_name": name,
#             "dosage": (dose + (unit and (' ' + unit) or "")),
#             "frequency": freq,
#             "duration": ""
#         })

#     # Fallback NER (just in case regex misses something)
#     ents = NER(text)
#     druglike = set()
#     for e in ents:
#         if e["entity_group"] in {"ORG", "MISC", "PER"} and len(e["word"]) > 2:
#             druglike.add(e["word"])

#     for d in druglike:
#         if not any(d.lower() == it["drug_name"].lower() for it in items):
#             items.append({"drug_name": d, "dosage": "", "frequency": "", "duration": ""})

#     # Deduplicate by drug name
#     dedup = {}
#     for it in items:
#         dedup[it["drug_name"].lower()] = it

#     return list(dedup.values())


#READING ONLY TEXT NOT DETECTING THE DRUG NAMES LIKE SENTENCES


# import re
# from pypdf import PdfReader

# # Regex to capture drug names with optional dose, unit, frequency, duration
# DRUG_REGEX = re.compile(
#     r"(?P<name>[A-Za-z][A-Za-z\-\s]{1,50})"                      # Drug name
#     r"(?:\s*(?P<dose>\d+\.?\d*)\s*(?P<unit>mg|g|mcg|ml|IU)?)?"  # Optional dose + unit
#     r"(?:\s*(?P<freq>(once|twice|thrice|daily|every\s+\d+\s*(h|hours)|take\s+\w+\s+times\s+daily)))?"  # Optional frequency
#     r"(?:\s*(?P<duration>(for\s+\d+\s*(days?|weeks?|months?))))?",  # Optional duration
#     re.IGNORECASE
# )

# # Frequency/duration keywords to attach
# FREQ_DURATION_KEYWORDS = r"^(take|once|twice|thrice|daily|every|for)\b"

# def clean_text(raw: str) -> str:
#     """Normalize text from PDF or form inputs"""
#     text = raw.replace("\n", " ")                     # Replace newlines with spaces
#     text = re.sub(r"[,\.;:]+", " , ", text)           # Treat punctuation as separators
#     text = re.sub(r"\s*##\s*", "", text)             # Remove broken OCR hashes
#     text = re.sub(r"\s{2,}", " ", text)              # Collapse multiple spaces
#     return text.strip()

# def extract_text_from_pdf(file_path: str) -> str:
#     """Extract text from PDF and clean it"""
#     try:
#         reader = PdfReader(file_path)
#         raw = " ".join(page.extract_text() or "" for page in reader.pages)
#         return clean_text(raw)
#     except Exception:
#         return ""

# def extract_drug_items(raw_text: str):
#     """Extract structured drug items: name, dose, frequency, duration"""
#     text = clean_text(raw_text)

#     # Find all matches using regex
#     matches = list(DRUG_REGEX.finditer(text))
#     items = []

#     for i, m in enumerate(matches):
#         name = m.group("name").strip()
#         dose = m.group("dose") or ""
#         unit = m.group("unit") or ""
#         freq = (m.group("freq") or "").strip()
#         duration = (m.group("duration") or "").strip()

#         # Capitalize each word in drug name
#         name = " ".join([w.capitalize() for w in name.split()])

#         # Try to merge frequency/duration if they appear after this drug but not captured
#         next_start = matches[i+1].start() if i+1 < len(matches) else len(text)
#         after_drug = text[m.end():next_start].strip()

#         if after_drug:
#             # Look for frequency/duration keywords
#             extra_freq = re.search(FREQ_DURATION_KEYWORDS + r".*?(?=,|$)", after_drug, re.IGNORECASE)
#             if extra_freq:
#                 val = extra_freq.group().strip()
#                 # Decide if it's duration or frequency
#                 if val.lower().startswith("for"):
#                     duration = val.capitalize()
#                 else:
#                     freq = val.capitalize()

#         items.append({
#             "drug_name": name,
#             "dosage": (dose + (unit and (' ' + unit) or "")),
#             "frequency": freq,
#             "duration": duration
#         })

#     # Deduplicate
#     dedup = {}
#     for it in items:
#         dedup[it["drug_name"].lower()] = it

#     return list(dedup.values())





#READING ALL THE DOCUMENTS EXCEPT TEXT

# import re
# import mimetypes
# from pypdf import PdfReader
# from PIL import Image
# import pytesseract
# from pdf2image import convert_from_path
# from transformers import pipeline

# # ✅ Explicit Tesseract path (so VS Code always finds it)
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# # Configure pytesseract for better handwriting recognition
# CUSTOM_OCR_CONFIG = r"--oem 1 --psm 6"

# # Load NER model once
# NER = pipeline("token-classification", model="dslim/bert-base-NER", aggregation_strategy="simple")

# # Regex to capture drug names with optional dose, unit, frequency, duration
# DRUG_REGEX = re.compile(
#     r"(?P<name>[A-Za-z][A-Za-z\-\s]{1,50})"                       # drug name
#     r"(?:\s*(?P<dose>\d+\.?\d*)\s*(?P<unit>mg|g|mcg|ml|IU)?)?"    # dose + unit
#     r"(?:\s*(?P<freq>(once|twice|thrice|daily|every\s+\d+\s*(h|hours)|take\s+\w+\s+times\s+daily)))?"  # frequency
#     r"(?:\s*(?P<duration>(for\s+\d+\s*(days?|weeks?|months?))))?",  # duration
#     re.IGNORECASE
# )

# FREQ_DURATION_KEYWORDS = r"^(take|once|twice|thrice|daily|every|for)\b"


# def clean_text(raw: str) -> str:
#     """Normalize text from PDF/OCR/Text"""
#     text = raw.replace("\n", " ")
#     text = re.sub(r"[,\.;:]+", " , ", text)
#     text = re.sub(r"\s*##\s*", "", text)
#     text = re.sub(r"\s{2,}", " ", text)
#     return text.strip()


# def extract_text_from_pdf(file_path: str) -> str:
#     """Extract text from machine-readable PDF"""
#     try:
#         reader = PdfReader(file_path)
#         raw = " ".join(page.extract_text() or "" for page in reader.pages)
#         return clean_text(raw)
#     except Exception:
#         return ""


# def extract_text_from_scanned_pdf(file_path: str) -> str:
#     """Extract text from scanned PDF via OCR"""
#     try:
#         pages = convert_from_path(file_path)
#         raw = " ".join([pytesseract.image_to_string(p, config=CUSTOM_OCR_CONFIG, lang="eng") for p in pages])
#         return clean_text(raw)
#     except Exception:
#         return ""


# def extract_text_from_image(file_path: str) -> str:
#     """Extract text from images (OCR, with handwriting tuning)"""
#     try:
#         img = Image.open(file_path)
#         raw = pytesseract.image_to_string(img, config=CUSTOM_OCR_CONFIG, lang="eng")
#         return clean_text(raw)
#     except Exception:
#         return ""


# def extract_text(file_path: str) -> str:
#     """
#     Detect file type (PDF, Image, or plain text file) 
#     and extract text accordingly.
#     """
#     mime, _ = mimetypes.guess_type(file_path)

#     if mime == "application/pdf":
#         text = extract_text_from_pdf(file_path)
#         if not text.strip():  
#             return extract_text_from_scanned_pdf(file_path)
#         return text

#     elif mime and mime.startswith("image/"):
#         return extract_text_from_image(file_path)

#     elif mime and mime.startswith("text/"):
#         with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
#             return clean_text(f.read())

#     return ""


# def extract_drug_items(raw_text: str):
#     """Extract structured drug items: name, dose, frequency, duration"""
#     text = clean_text(raw_text)
#     matches = list(DRUG_REGEX.finditer(text))
#     items = []

#     for i, m in enumerate(matches):
#         name = m.group("name").strip()
#         dose = m.group("dose") or ""
#         unit = m.group("unit") or ""
#         freq = (m.group("freq") or "").strip()
#         duration = (m.group("duration") or "").strip()

#         # Capitalize drug name
#         name = " ".join([w.capitalize() for w in name.split()])

#         # Look ahead for frequency/duration not captured
#         next_start = matches[i+1].start() if i+1 < len(matches) else len(text)
#         after_drug = text[m.end():next_start].strip()
#         if after_drug:
#             extra_freq = re.search(FREQ_DURATION_KEYWORDS + r".*?(?=,|$)", after_drug, re.IGNORECASE)
#             if extra_freq:
#                 val = extra_freq.group().strip()
#                 if val.lower().startswith("for"):
#                     duration = val.capitalize()
#                 else:
#                     freq = val.capitalize()

#         items.append({
#             "drug_name": name,
#             "dosage": (dose + (unit and (' ' + unit) or "")),
#             "frequency": freq,
#             "duration": duration
#         })

#     # --- Fallback with NER ---
#     ents = NER(text)
#     druglike = set()
#     for e in ents:
#         word = e["word"].strip(" ,.:;")
#         if e["entity_group"] in {"ORG", "MISC", "PER"} and len(word) > 2:
#             druglike.add(word)

#     for d in druglike:
#         if not any(d.lower() == it["drug_name"].lower() for it in items):
#             items.append({"drug_name": d, "dosage": "", "frequency": "", "duration": ""})

#     # Deduplicate by drug name
#     dedup = {}
#     for it in items:
#         dedup[it["drug_name"].lower()] = it

#     return list(dedup.values())



#FINAL UPDATED CODE

import re
import mimetypes
from pypdf import PdfReader
from pdf2image import convert_from_path
from PIL import Image
import pytesseract

# ----- Tesseract config -----
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
OCR_CONFIG = r"--oem 1 --psm 6"

# ----- Robust regex for drug extraction -----
DRUG_REGEX = re.compile(
    r"(?P<name>[A-Z][A-Za-z0-9\-\/\s]{1,50})"                          # Drug name
    r"\s*(?P<dose>\d+(?:\.\d+)?)?"                                     # Dose
    r"\s*(?P<unit>mg|g|mcg|ml|IU|units|caps|tablets|tab|capsule|puff|drops)?"  # Unit
    r"(?:\s*[-–]?\s*(?P<freq>[^,\.]{0,100}?))?"                        # Frequency (up to punctuation)
    r"(?:\s*(?P<duration>for\s+\d+\s*(?:days?|weeks?|months?)))?",      # Duration
    re.IGNORECASE
)

FREQ_DURATION_KEYWORDS = r"^(take|once|twice|thrice|daily|every|for|before|after|at)\b"

# ----- Text preprocessing -----
def clean_text(raw: str) -> str:
    text = raw.replace("\n", " ")                     # Flatten newlines
    text = re.sub(r"[•;]+", ",", text)               # Normalize punctuation
    text = re.sub(r"[-]{2,}", " ", text)             # Replace multiple hyphens
    text = re.sub(r"\s{2,}", " ", text)              # Collapse spaces
    text = text.strip()
    return text

# ----- Extract text from PDF -----
def extract_text_pdf(file_path: str) -> str:
    try:
        reader = PdfReader(file_path)
        raw = " ".join(page.extract_text() or "" for page in reader.pages)
        return clean_text(raw)
    except:
        return ""

# ----- Extract text from scanned PDF using OCR -----
def extract_text_scanned_pdf(file_path: str) -> str:
    try:
        pages = convert_from_path(file_path)
        raw = " ".join([pytesseract.image_to_string(p, config=OCR_CONFIG, lang="eng") for p in pages])
        return clean_text(raw)
    except:
        return ""

# ----- Extract text from images using OCR -----
def extract_text_image(file_path: str) -> str:
    try:
        img = Image.open(file_path)
        raw = pytesseract.image_to_string(img, config=OCR_CONFIG, lang="eng")
        return clean_text(raw)
    except:
        return ""

# ----- Generic file text extraction -----
def extract_text(file_path: str) -> str:
    mime, _ = mimetypes.guess_type(file_path)
    if mime == "application/pdf":
        text = extract_text_pdf(file_path)
        if not text.strip():  # fallback to OCR if PDF text empty
            text = extract_text_scanned_pdf(file_path)
        return text
    elif mime and mime.startswith("image/"):
        return extract_text_image(file_path)
    elif mime and mime.startswith("text/"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return clean_text(f.read())
    return ""

# ----- Extract only drug-related items -----
def extract_drug_items(raw_text: str):
    text = clean_text(raw_text)
    matches = list(DRUG_REGEX.finditer(text))
    items = []

    for m in matches:
        name = (m.group("name") or "").strip()
        dose = (m.group("dose") or "").strip()
        unit = (m.group("unit") or "").strip()
        freq = (m.group("freq") or "").strip()
        duration = (m.group("duration") or "").strip()

        if not name:
            continue

        # Capitalize drug name properly
        name = " ".join([w.capitalize() for w in name.split()])

        # Combine dose + unit
        dosage = (dose + (" " + unit if unit else "")).strip()

        # Append to list
        items.append({
            "drug_name": name,
            "dosage": dosage,
            "frequency": freq,
            "duration": duration
        })

    # Deduplicate by drug name
    dedup = {it["drug_name"].lower(): it for it in items}
    return list(dedup.values())

# ----- Main file processing -----
def process_file(file_path: str):
    text = extract_text(file_path)
    if not text:
        return []
    return extract_drug_items(text)

# ----- Example usage -----
if __name__ == "__main__":
    file_path = "sample_prescription.pdf"  # Replace with any input file
    drugs = process_file(file_path)
    for d in drugs:
        print(d)
