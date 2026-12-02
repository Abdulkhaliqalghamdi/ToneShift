import re

def verify_email(facts, generated):
    trans = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    out = generated.translate(trans)
    required = []
    for key in ("duration", "start_date"):
        if facts.get(key):
            required += re.findall(r"\d+", str(facts[key]).translate(trans))
    missing = [n for n in required if n not in out]
    recipient = facts.get("recipient")
    recipient_ok = True
    if recipient:
        tokens = [t for t in recipient.split() if len(t) > 3]
        recipient_ok = any(t in generated for t in tokens) if tokens else True
    structure = {
        "subject": bool(re.search(r"الموضوع\s*:", generated)),
        "greeting": any(x in generated for x in ("السلام عليكم", "سعادة", "الأستاذ")),
        "closing": any(x in generated for x in ("مع خالص", "وتفضلوا", "وتقبلوا"))
    }
    passed = not missing and recipient_ok
    return {"passed": passed, "missing_numeric_tokens": missing, "recipient_preserved": recipient_ok,
            "structure": structure, "human_review_required": True,
            "note": "اجتازت الفحوص الآلية المحددة، ويلزم تدقيق بشري." if passed else "توجد حقائق لم تجتز الفحص؛ راجع النص."}
