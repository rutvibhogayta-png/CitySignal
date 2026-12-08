# CitySignal prototype

A local Flask prototype for a multi-category community request feed.

## Included
- Public feed of approved requests
- Category filtering and basic search
- Request submission with optional image
- Private-by-default pending review
- Demo moderator approval/rejection queue
- Support counter
- Basic image readability check using Pillow

## Important limitations
This is a learning prototype, not a production service.
- The image check is NOT an AI authenticity detector. It only attempts to verify that the file is a readable image.
- No user authentication or role-based access control is implemented.
- The moderator page and image route are intentionally simple demo routes and are NOT safe to expose publicly.
- Uploaded files need production-grade private storage, access control, malware scanning, retention rules and consent handling.
- No real NGO verification, geolocation verification, independent fulfilment confirmation or AI model is implemented.
- Do not upload real children's images or sensitive personal information.

## Run on Windows
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Suggested next development steps
1. Add authentication and role-based permissions.
2. Separate public request summaries from restricted evidence.
3. Add organisation onboarding and manual verification.
4. Add commitments, delivery records and independent confirmation.
5. Build a properly evaluated image-forensics pipeline using a labelled dataset.
# CitySignal
