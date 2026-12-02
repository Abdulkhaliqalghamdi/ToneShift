# ToneShift
Saudi Arabic to professional Modern Standard Arabic correspondence.

This is a runnable research prototype and training scaffold. It is **not** a trained model or a completed experimental result. Fine-tuning requires a GPU runtime and a sufficiently large, human-reviewed dataset.

## Features
- Streamlit interface
- LangGraph workflow
- Conservative extraction of recipient, dates, numbers and intent
- Clarification when recipient is missing
- Qwen3 generation
- Deterministic factual checks
- QLoRA/SFT training script
- Teacher-model synthetic-data candidate generation
- Evaluation script

## Setup
Python 3.10/3.11 recommended.

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Set MODEL_PATH in `.env` to `Qwen/Qwen3-4B` initially, then to the trained adapter/model folder.

## Dataset
JSONL records use:
```json
{"id":"ex-001","source":"أبي إجازة 3 أيام تبدأ 15 ديسمبر","facts":{"recipient":"مدير الموارد البشرية","duration":"3 أيام","start_date":"15 ديسمبر","intent":"طلب إجازة"},"target":"..."}
```
The included rows are illustrative placeholders only. Replace them with hundreds of distinct, manually reviewed examples. Split by scenario (not random near-duplicate text). Keep the Golden Test Set isolated from training and prompt development.

## Synthetic data
```bash
python scripts/generate_synthetic.py --input data/raw_scenarios.jsonl --output data/candidates.jsonl --model Qwen/Qwen3-8B
```
Teacher output is a candidate only. Human-review every item before training.

## Fine-tuning
Run on a compatible CUDA GPU:
```bash
python scripts/train_qlora.py --config configs/training.yaml
```
Tune batch size, gradient accumulation and sequence length to actual GPU memory.

## Evaluation
```bash
python scripts/evaluate.py --input data/golden_test.jsonl --model Qwen/Qwen3-4B --output results/base.jsonl
```
Repeat with the fine-tuned model, same test set and same decoding settings. Report fact precision/recall, human-rated formality/structure, multi-turn success, latency and peak GPU memory. Do not treat the automatic verifier as an independent evaluator of itself.

## Colab and Drive
Upload/extract this ZIP in Google Drive, open Colab, select a GPU runtime, mount Drive, install requirements, and run the training command from this folder. See `COLAB_QUICKSTART.md`. Colab GPU/session availability depends on Google and the account. The account owner must start/authenticate the runtime; never share passwords or access tokens in chat.

## Limitations
Regex extraction is a baseline and will miss some dialect forms. Automatic verification cannot fully judge meaning or detect every invented claim; human review is required. The system drafts emails only and does not send them.

## Team
Khalaf Mesfer Aldoosri (225473); Abdulrahman Ibrahim Aljabir (225468); Abdulkhaliq Mohammed Alghamdi (225487); Ziyad Alshamrani (225494).
