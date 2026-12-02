# Colab quick start
1. Upload/extract the ZIP in Google Drive.
2. Open Colab and select a GPU runtime.
3. Run:
```python
from google.colab import drive
drive.mount('/content/drive')
%cd /content/drive/MyDrive/ToneShift
!pip install -r requirements.txt
!nvidia-smi
!python scripts/train_qlora.py --config configs/training.yaml
```
4. Ensure train/validation JSONL contain reviewed data before training.
5. Save `outputs/` and evaluation artifacts to Drive. Google controls GPU availability and session duration. Authenticate inside your own Colab session; do not share passwords or tokens.
