# Flask Hiring Test - Inventory Management (Sample implementation)

This is a sample Flask application implementing the **Flask Hiring Test** requirements:
- Models: Product, Location, ProductMovement
- Views: Add/Edit/View Product, Location, ProductMovement
- Report: Balance quantity in each location (Product, Warehouse, Qty)

## Quick start (local)

1. Create venv and install:
```bash
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

2. Initialize DB and seed sample data:
```bash
python seed.py
```

3. Run the app:
```bash
export FLASK_APP=app.py
export FLASK_ENV=development
flask run
# or
python app.py
```

4. Open http://127.0.0.1:5000

## How to submit to GitHub
```bash
git init
git add .
git commit -m "Flask Hiring Test implementation"
# create repo on GitHub and push:
git remote add origin <your-github-repo-url>
git branch -M main
git push -u origin main
```

## Notes
- Uses SQLite for simplicity (file `inventory.db`).
- Simple Bootstrap UI (via CDN) for clean forms and grid views.
- `seed.py` creates 4 products, 4 locations and ~20 movements for testing.


## Morse Code Converter

This project includes a simple **Morse Code Converter** web page at `/morse`.


**Usage (web UI)**


- Open the app in your browser (e.g. `http://127.0.0.1:5000/morse`).

- Choose **Encode** to convert plain text to Morse code. Letters are converted to sequences of `.` and `-`. Words are separated by ` / ` and letters by spaces.

- Choose **Decode** to convert Morse code back to text. Use spaces between letters and `/` between words. Unknown tokens become `?`.


**Examples**


- Encode: `Hello World` → `.... . .-.. .-.. --- / .-- --- .-. .-.. -..`

- Decode: `.... . .-.. .-.. --- / .-- --- .-. .-.. -..` → `HELLO WORLD`


**API (simple POST)**


You can POST form data to `/morse` with fields `mode` (`encode` or `decode`) and `text`.


```bash
curl -X POST -F "mode=encode" -F "text=Hello" http://127.0.0.1:5000/morse
```

This will return an HTML page with the converted result. The project does not provide a JSON API for morse by default, but you can add one by modifying `app.py`.

