import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from .config import MODEL_PATH, MAX_NEW_TOKENS, TEMPERATURE

class EmailGenerator:
    def __init__(self, model_path=MODEL_PATH):
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_path, torch_dtype=dtype, device_map="auto", trust_remote_code=True)
    def generate(self, source, facts, instruction=""):
        prompt = (
            "أنت مساعد لصياغة المراسلات الإدارية بالعربية الفصحى. حافظ على الحقائق ولا تخترع أسماء أو تواريخ أو أرقاماً. "
            "أخرج الموضوع والتحية والمتن والخاتمة.\n"
            f"الرسالة الأصلية: {source}\nالحقائق المؤكدة: {facts}\nالتعديل: {instruction or 'لا يوجد'}\nالبريد الرسمي:"
        )
        chat = self.tokenizer.apply_chat_template([{"role":"user","content":prompt}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        inputs = self.tokenizer(chat, return_tensors="pt").to(self.model.device)
        with torch.no_grad():
            output = self.model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=TEMPERATURE > 0, temperature=max(TEMPERATURE, 0.01), pad_token_id=self.tokenizer.eos_token_id)
        return self.tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
