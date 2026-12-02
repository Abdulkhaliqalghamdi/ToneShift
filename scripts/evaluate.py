import argparse,json,time,torch
from pathlib import Path
from transformers import AutoModelForCausalLM,AutoTokenizer
from toneshift.verification import verify_email
def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--model",required=True); p.add_argument("--output",required=True); a=p.parse_args()
    tok=AutoTokenizer.from_pretrained(a.model,trust_remote_code=True)
    model=AutoModelForCausalLM.from_pretrained(a.model,device_map="auto",torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,trust_remote_code=True)
    rows=[]; times=[]
    with open(a.input,encoding="utf-8") as f:
        for line in f:
            r=json.loads(line); prompt=f"اكتب بريداً رسمياً دون اختراع حقائق.\\nالرسالة: {r['source']}\\nالحقائق: {r.get('facts',{})}\\nالبريد:"
            chat=tok.apply_chat_template([{"role":"user","content":prompt}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            x=tok(chat,return_tensors="pt").to(model.device); t=time.perf_counter()
            with torch.no_grad(): y=model.generate(**x,max_new_tokens=450,do_sample=False)
            elapsed=time.perf_counter()-t; times.append(elapsed); out=tok.decode(y[0][x["input_ids"].shape[1]:],skip_special_tokens=True)
            rows.append({"id":r.get("id"),"source":r["source"],"reference":r.get("target"),"prediction":out,"verification":verify_email(r.get("facts",{}),out),"latency_seconds":elapsed})
    Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    with open(a.output,"w",encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False)+"\\n")
    print({"n":len(rows),"auto_pass_rate":sum(r["verification"]["passed"] for r in rows)/max(1,len(rows)),"mean_latency":sum(times)/max(1,len(times)),"peak_gpu_memory_gb":round(torch.cuda.max_memory_allocated()/1e9,3) if torch.cuda.is_available() else None,"human_review_required":True})
if __name__=="__main__": main()
