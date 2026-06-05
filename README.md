# DocSummarizer 📄🤖

> AI-powered document summarizer that connects to your Google Drive, parses PDFs/DOCXs/TXTs, and generates concise summaries using Google's Gemini API — served through a polished Flask web interface.

---

## Features

- 🔗 **Google Drive OAuth2** — Secure read-only access to your Drive files with proper state validation
- 📄 **Multi-format parsing** — PDF (PyMuPDF / pdfplumber), DOCX (python-docx), TXT, Google Docs
- 🤖 **AI Summarization** — Google Gemini generates 5-10 sentence summaries per document
- 🌐 **Web Interface** — Clean, styled HTML table with document links
- ⬇️ **Export** — Download results as **CSV** or **PDF** report
- 🔐 **Secure OAuth2 Flow** — Traditional OAuth2 implementation with session-based state management

---

## Prerequisites

- Python 3.10+
- A Google Cloud project with the **Google Drive API** enabled
- A **Google Gemini API key** (for AI-powered summarization)
- A modern web browser

---

## Setup

### 1. Clone or create the project

```bash
cd doc-summarizer
```

### 2. Create a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Google OAuth2

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services → Library** and search for **Google Drive API**
4. Click **Google Drive API** and select **Enable**
5. Go to **APIs & Services → Credentials** and click **Create Credentials** → **OAuth Client ID**
6. If prompted to create an OAuth consent screen first:
   - Choose **External** user type
   - Fill in the app name (e.g., "DocSummarizer")
   - Add your email as a test user
   - Skip optional fields and submit
7. Return to **Credentials** and create **OAuth Client ID** → **Web application**
8. Under **Authorized redirect URIs**, add: `http://localhost:5000/oauth2callback`
9. Click **Create** and download the JSON file
10. Save it as **`credentials.json`** in the project root directory

### 5. Get your Google Gemini API key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click **Create API Key** → **Create API key in new project**
3. Copy your API key (it will start with `AIza...`)
4. Keep it secure — treat it like a password

### 6. Configure environment variables

Create a `.env` file in the project root with your API keys:

```env
GEMINI_API_KEY=your-google-gemini-api-key-here
FLASK_SECRET_KEY=your-random-secret-key-here
```

**To generate a random Flask secret:**
```python
python -c "import secrets; print(secrets.token_hex(32))"
```

**Environment Variable Reference:**
- `GEMINI_API_KEY` — Your Google Gemini API key (required)
- `FLASK_SECRET_KEY` — Random secret for Flask sessions (required)

### 7. Run the application

```bash
python app.py
```

The app will start on **http://localhost:5000**

---

## Usage

1. **Authenticate**: Click **"Connect Google Drive"** and sign in with your Google account
2. **Specify folder**: Paste a Google Drive Folder ID (found in the URL: `drive.google.com/drive/folders/`**`<FOLDER_ID>`**)
   - Leave blank to summarize files from your Drive root
3. **Summarize**: Click **"Summarize Folder"** and wait for AI processing
4. **Review results**: View summaries in the table
   - Click **"Open in Drive"** to view original documents
5. **Export**: Save results as **CSV** or **PDF** using the export buttons

---

## Project Structure

```
doc-summarizer/
├── app.py                    # Main Flask application
├── credentials.json          # Google OAuth2 credentials (create this)
├── .env                      # Environment variables (create this)
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── templates/
│   └── index.html           # Web interface
└── utils/
    ├── __init__.py
    ├── parser.py            # Document parsing (PDF, DOCX, TXT)
    ├── summarizer.py        # AI summarization logic
    └── pdf_export.py        # PDF report generation
```

---

## Troubleshooting

### "Missing code verifier" or OAuth2 errors
- **Solution**: Clear your browser cookies for localhost:5000 and restart the Flask app
- The OAuth2 flow uses session-based state management; clearing cookies resets the session

### "credentials.json not found"
- Make sure you've downloaded the OAuth2 credentials from Google Cloud Console
- The file must be named exactly `credentials.json` and placed in the project root

### "GEMINI_API_KEY not found"
- Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Create a `.env` file in the project root with your Gemini API key
- Restart the Flask app after adding the `.env` file

### Document parsing fails
- Check that the document format is supported: **PDF**, **DOCX**, **TXT**, or **Google Docs**
- Large files (>50MB) may timeout; try processing smaller files first

### Summarization is slow
- The AI model is processing your documents. Summarizing 10+ documents can take 1-2 minutes
- Check your OpenAI account for rate limits if requests fail

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework |
| `python-dotenv` | Load environment variables from `.env` |
| `google-auth-oauthlib` | Google OAuth2 authentication |
| `google-api-python-client` | Google Drive API access |
| `google-generativeai` | Google Gemini API summarization |
| `PyMuPDF` | PDF text extraction |
| `python-docx` | DOCX file parsing |
| `pdfplumber` | Advanced PDF processing |
| `reportlab` | PDF report generation |

---

## License

MIT License — feel free to use and modify

---

## Notes

- **Security**: Always use strong, random values for `FLASK_SECRET_KEY`
- **Rate Limits**: Be mindful of OpenAI and Google Drive API rate limits
- **Production**: For production use, set `SESSION_COOKIE_SECURE=True` and use HTTPS
- **Scopes**: The app requests read-only access to Google Drive (`drive.readonly`)

├── app.py                  # Flask application & routes
├── requirements.txt        # Python dependencies
├── credentials.json        # Google OAuth2 client secrets (not committed)
├── templates/
│   └── index.html          # Styled web interface
└── utils/
    ├── __init__.py
    ├── parser.py           # PDF / DOCX / TXT text extraction
    ├── summarizer.py       # OpenAI GPT summarization
    └── pdf_export.py       # ReportLab PDF report generation
```

---

## Supported File Types

| Format | Library Used |
|--------|-------------|
| `.pdf` | PyMuPDF (primary), pdfplumber (fallback) |
| `.docx` | python-docx |
| `.txt` | Built-in (UTF-8 / Latin-1 fallback) |
| Google Docs | Exported as DOCX via Drive API |

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | — | Your OpenAI API key |
| `FLASK_SECRET_KEY` | ✅ Yes | `dev-secret-change-in-prod` | Flask session secret |
| `OPENAI_MODEL` | ❌ No | `gpt-3.5-turbo` | OpenAI model to use |

---

## Security Notes

- `credentials.json` is **never** committed — add it to `.gitignore`
- The app requests only `drive.readonly` scope — no write access to your Drive
- Session tokens are stored server-side via Flask sessions

---

## Troubleshooting

**`redirect_uri_mismatch` error**
→ Ensure `http://localhost:5000/oauth2callback` is added to your OAuth client's Authorized Redirect URIs in Google Cloud Console.

**`OPENAI_API_KEY not set` in summary**
→ Export the `OPENAI_API_KEY` environment variable before running the app.

**`ModuleNotFoundError: fitz`**
→ Run `pip install PyMuPDF`

---

## License

MIT
