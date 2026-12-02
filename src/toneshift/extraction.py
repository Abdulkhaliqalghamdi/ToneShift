import re

def extract_facts(text, confirmed=None):
    facts = {"recipient": None, "duration": None, "start_date": None, "numbers": [], "intent": None}
    patterns = [r"(?:إلى|لـ)\s+(مدير(?:ة)?\s+[^،.!؟\n]+)", r"(?:إلى|لـ)\s+(قسم\s+[^،.!؟\n]+)", r"(?:إلى|لـ)\s+(الموارد البشرية)"]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            facts["recipient"] = match.group(1).strip()
            break
    duration = re.search(r"(\d+|واحد|واحدة|اثنين|ثلاثة|ثلاث|أربعة|خمسة|ستة|سبعة|ثمانية|تسعة|عشرة)\s*(يوم|أيام|أسبوع|أسابيع)", text)
    if duration:
        facts["duration"] = duration.group(0)
    months = r"(يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)"
    date = re.search(rf"(\d{{1,2}}\s+{months})", text)
    if date:
        facts["start_date"] = date.group(1)
    facts["numbers"] = re.findall(r"\d+(?:[.,]\d+)?", text)
    if any(w in text for w in ["إجازة", "اجازة"]):
        facts["intent"] = "طلب إجازة"
    elif "اجتماع" in text:
        facts["intent"] = "ترتيب اجتماع"
    elif any(w in text for w in ["طلب", "أحتاج", "احتاج", "أرجو"]):
        facts["intent"] = "طلب إداري"
    if confirmed:
        facts.update({k:v for k,v in confirmed.items() if v not in (None, "", [])})
    return facts

def missing_required_fields(facts):
    return ["recipient"] if not facts.get("recipient") else []
