import argparse, json, torch
from transformers import AutoModelForCausalLM, AutoTokenizer

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True); p.add_argument("--output",required=True); p.add_argument("--model",default="Qwen/Qwen3-8B")
    a=p.parse_args()
    tok=AutoTokenizer.from_pretrained(a.model,trust_remote_code=True)
    model=AutoModelForCausalLM.from_pretrained(a.model,device_map="auto",torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,trust_remote_code=True)
    with open(a.input,encoding="utf-8") as src, open(a.output,"w",encoding="utf-8") as dst:
        for line in src:
            row=json.loads(line)
            prompt=f"حوّل إلى بريد عربي رسمي مع الحفاظ على الحقائق وعدم اختراع معلومات.\\nالرسالة: {row['source']}\\nالحقائق: {row.get('facts',{})}\\nالبريد:"
            chat=tok.apply_chat_template([{"role":"user","content":prompt}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            x=tok(chat,return_tensors="pt").to(model.device)
            with torch.no_grad(): y=model.generate(**x,max_new_tokens=500,do_sample=False)
            row["target"]=tok.decode(y[0][x["input_ids"].shape[1]:],skip_special_tokens=True).strip()
            row["review_status"]="PENDING_HUMAN_REVIEW"
            dst.write(json.dumps(row,ensure_ascii=False)+"\\n")
    print("Candidates generated. Human review is mandatory.")
if __name__=="__main__": main()
