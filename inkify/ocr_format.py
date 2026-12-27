"""Format OCR line output for readable editing while retaining source wording."""
import re

SECTION = re.compile(r"\bSECTION\s*[-–: ]\s*([A-D])\b", re.I)
QUESTION = re.compile(r"(?<=[?.])\s+(?=(?:What|Which|Explain|Mention|Compare|Draw|Find|Solve|Describe|Analyze|Classify|Identify|How|Justify)\b)", re.I)

def format_exam_text(text):
    """Separate section headings and likely questions, joining wrapped OCR lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = SECTION.sub(lambda match: "\n\nSECTION-" + match.group(1).upper() + "\n\n", text)
    # Keep common document headings on separate lines.
    text = re.sub(r"(?im)^\s*(SUPPLEMENTARY EXAMINATION[^\n]*|BASIC INSTRUMENTATION[^\n]*|BASIC INSTRUMENTATION|BASIC INSTRUMENTATION)\s*$", r"\n\1\n", text)
    blocks = re.split(r"\n\s*\n", text)
    formatted = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        # Short metadata lines remain separate until ordinary prose begins.
        current = []
        for line in lines:
            if re.fullmatch(r"SECTION-[A-D]", line, re.I) or re.match(r"^(?:Time:|Full Marks:|EE\s*10003|Year B\.Tech|\(For 2022)", line, re.I):
                if current:
                    formatted.append(" ".join(current))
                    current = []
                formatted.append(line)
            elif re.match(r"^(?:\(?[a-d]\)|\d+[.)])\s+", line, re.I):
                if current:
                    formatted.append(" ".join(current))
                current = [line]
            else:
                current.append(line)
        if current:
            formatted.append(" ".join(current))
    result = "\n\n".join(formatted)
    result = QUESTION.sub("\n\n", result)
    # OCR sometimes drops punctuation between adjacent exam prompts.
    result = re.sub(r"(?<=[a-z,]) +(?=(?:What|Which|Explain|Mention|Compare|Draw|Find|Solve|Describe|Analyze|Classify|Identify)\b)", "\n\n", result)
    return result.strip()
