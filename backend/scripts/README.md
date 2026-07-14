# Backend utility scripts (smoke tests, evaluation)

Run from the repository root (each script adds `backend/` to `sys.path` and chdirs there):

```bash
python backend/scripts/connectivity_check.py --base-url http://localhost:8000
python backend/scripts/bootstrap_smoke_test.py --base-url http://localhost:8000
python backend/scripts/auth_smoke_test.py --base-url http://localhost:8000
python backend/scripts/yolo_live_smoke_test.py
python backend/scripts/evaluate_test_split.py --json-out logs/eval_test_report.json
```

Training / YOLO retrain tooling lives under `backend/training_scripts/`.
