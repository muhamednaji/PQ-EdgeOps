# PQ-EdgeOps Dashboard

Streamlit telemetry dashboard for PQ-EdgeOps Round-1.

## Run on Windows PowerShell

```powershell
python -m pip install -r ui/requirements.txt
python -m pytest tests/test_ui_contract.py -v
python -m streamlit run ui/dashboard.py
```
