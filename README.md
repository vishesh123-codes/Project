# django-phone-api

A minimal Django + DRF project that exposes a single endpoint to process uploaded CSV/XLSX files and analyze Indian mobile numbers.

## Quick start (Windows / PowerShell)

1. Create & activate venv:
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

2. Install dependencies:
```powershell
pip install -r requirements.txt
```

3. Run migrations and start server:
```powershell
python manage.py migrate
python manage.py runserver
```

4. Endpoint:
```
POST http://127.0.0.1:8000/api/process-phonefile/
```
Form-data:
- `file` (file) : choose CSV or XLSX
- `column` (text, optional) : column name or 0-based index; default `phone`

Example curl:
```bash
curl -X POST "http://127.0.0.1:8000/api/process-phonefile/" -F "file=@sample_phones.csv" -F "column=phone"
```

## Notes
- Uses SQLite so no DB setup required.
- The view strips non-digit characters and validates Indian mobile numbers (10 digits starting with 6/7/8/9).
- A sample file `sample_phones.csv` and a Postman collection are included.
