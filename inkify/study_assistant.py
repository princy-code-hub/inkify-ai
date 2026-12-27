import re
from collections import Counter

STOP = set("the a an and or is are of to in on for with it this that as by be from".split())

def study_notes(text):
    """Produce local extractive study prompts and summaries from text."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    if not sentences:
        raise ValueError("Paste study material first.")
    words = re.findall(r"[a-z]+", text.lower())
    counts = Counter(w for w in words if w not in STOP and len(w)>2)
    ranked = sorted(range(len(sentences)), key=lambda i: sum(counts[w] for w in re.findall(r"[a-z]+", sentences[i].lower())) / max(1, len(sentences[i].split())), reverse=True)
    chosen = [sentences[i] for i in sorted(ranked[:5])]
    terms = [word for word, _ in counts.most_common(4)]
    definitions = [sentence for sentence in sentences if re.search(r"\b(?:is defined as|refers to|means|is an?|are)\b", sentence, re.I)][:4]
    return {
        "Summary": " ".join(chosen[:3]),
        "Key points": "\n".join("- "+s for s in chosen),
        "Chapter headings": "\n".join("- "+w.title() for w in terms),
        "Definitions": "\n".join("- " + s for s in definitions) or "No explicit definitions found in the source.",
        "Revision notes": "\n".join("- "+s for s in chosen),
        "Practice questions": "\n".join("What does the passage say about " + w + "?" for w in terms),
        "Flashcards": "\n".join(w.title()+" → Explain using the source." for w in terms),
        "Multiple-choice questions": "Use the key points to create and check answer choices."
    }

