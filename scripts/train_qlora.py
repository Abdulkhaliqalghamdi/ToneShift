import argparse, yaml, torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

def fmt(row):
    prompt=f"حوّل رسالة العمل السعودية إلى بريد عربي فصيح دون اختراع معلومات.\\nالرسالة: {row['source']}\\nالحقائق: {row.get('facts',{})}\\nالبريد:"
    return {"text":f"<|im_start|>user\\n{prompt}<|im_end|>\\n<|im_start|>assistant\\n{row['target']}<|im_end|>"}
def main():
    p=argparse.ArgumentParser(); p.add_argument("--config",default="configs/training.yaml"); a=p.parse_args()
    c=yaml.safe_load(open(a.config,encoding="utf-8"))
    q=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",bnb_4bit_compute_dtype=torch.float16,bnb_4bit_use_double_quant=True)
    model=AutoModelForCausalLM.from_pretrained(c["model_name"],quantization_config=q,device_map="auto",trust_remote_code=True)
    tok=AutoTokenizer.from_pretrained(c["model_name"],trust_remote_code=True)
    if tok.pad_token is None: tok.pad_token=tok.eos_token
    ds=load_dataset("json",data_files={"train":c["train_file"],"validation":c["validation_file"]})
    ds=ds.map(fmt,remove_columns=ds["train"].column_names)
    peft=LoraConfig(r=c["lora_r"],lora_alpha=c["lora_alpha"],lora_dropout=c["lora_dropout"],bias="none",task_type="CAUSAL_LM",target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"])
    args=SFTConfig(output_dir=c["output_dir"],num_train_epochs=c["epochs"],per_device_train_batch_size=c["batch_size"],per_device_eval_batch_size=1,gradient_accumulation_steps=c["gradient_accumulation"],learning_rate=c["learning_rate"],logging_steps=10,eval_strategy="epoch",save_strategy="epoch",load_best_model_at_end=True,max_seq_length=c["max_seq_length"],packing=False,fp16=True,report_to="none")
    trainer=SFTTrainer(model=model,args=args,train_dataset=ds["train"],eval_dataset=ds["validation"],peft_config=peft,processing_class=tok)
    trainer.train(); trainer.save_model(c["output_dir"]); tok.save_pretrained(c["output_dir"])
if __name__=="__main__": main()
