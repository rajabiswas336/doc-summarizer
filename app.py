"""
Document Summarizer – Flask App
"""

import os
import io
import csv
import json
import tempfile
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, jsonify, request, send_file, redirect, url_for, session
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from utils.parser import extract_text
from utils.summarizer import summarize_text
from utils.pdf_export import generate_pdf_report

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-prod")

# Detect production environment
_IS_PRODUCTION = os.environ.get("RENDER", "") == "true" or os.environ.get("IS_PRODUCTION", "") == "true"

app.config['SESSION_COOKIE_SECURE'] = _IS_PRODUCTION
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 600  # 10 minutes

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
CLIENT_SECRETS_FILE = "credentials.json"

# Dynamic redirect URI: reads from env var, falls back to localhost for dev
REDIRECT_URI = os.environ.get("OAUTH_REDIRECT_URI", "http://localhost:5000/oauth2callback")


def _ensure_credentials_file():
    """Create credentials.json from env var if it doesn't exist on disk.
    
    This is needed for platforms like Render where you can't upload files,
    so the OAuth client config is stored as an environment variable instead.
    """
    if os.path.exists(CLIENT_SECRETS_FILE):
        return
    creds_json = os.environ.get("GOOGLE_OAUTH_CREDENTIALS_JSON")
    if creds_json:
        with open(CLIENT_SECRETS_FILE, "w") as f:
            f.write(creds_json)
        print("[startup] Created credentials.json from environment variable.")
    else:
        print("[startup] WARNING: No credentials.json found and GOOGLE_OAUTH_CREDENTIALS_JSON not set.")


_ensure_credentials_file()

SUPPORTED_MIME = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/plain": ".txt",
    "application/vnd.google-apps.document": ".gdoc",
}


def get_credentials():
    if "credentials" not in session:
        return None
    return Credentials(**session["credentials"])


def save_credentials(creds):
    session["credentials"] = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": creds.scopes,
    }


@app.route("/")
def index():
    authenticated = get_credentials() is not None
    return render_template("index.html", authenticated=authenticated)
@app.route("/authorize")
def authorize():
    flow = Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    # Disable PKCE for traditional OAuth2 flow (suitable for web servers)
    auth_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        code_challenge=None,
        code_challenge_method=None
    )

    session.permanent = True
    session["state"] = state
    session.modified = True

    return redirect(auth_url)


@app.route("/oauth2callback")
def oauth2callback():
    state = session.get("state")
    
    try:
        flow = Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE,
            scopes=SCOPES,
            state=state,
            redirect_uri=REDIRECT_URI
        )
        
        # Disable PKCE for traditional OAuth2 flow
        flow.fetch_token(
            authorization_response=request.url,
            code_challenge=None,
            code_challenge_method=None
        )
        
        save_credentials(flow.credentials)
        session.pop("state", None)
        session.modified = True
        
        return redirect(url_for("index"))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"OAuth2 error: {str(e)}"}), 400


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    creds = get_credentials()
    if not creds:
        return jsonify({"error": "Not authenticated"}), 401

    data = request.get_json(silent=True) or {}

    # Clean folder_id — accept full URL or just the ID
    folder_id = data.get("folder_id", "root").strip()
    if "folders/" in folder_id:
        folder_id = folder_id.split("folders/")[-1].split("?")[0].strip()
    if "?" in folder_id:
        folder_id = folder_id.split("?")[0].strip()
    if not folder_id:
        folder_id = "root"

    try:
        service = build("drive", "v3", credentials=creds)
        results = []

        query = f"'{folder_id}' in parents and trashed = false"
        mime_filter = " or ".join(f"mimeType='{m}'" for m in SUPPORTED_MIME)
        query += f" and ({mime_filter})"

        response = service.files().list(
            q=query,
            fields="files(id, name, mimeType, webViewLink, size)",
            pageSize=20,
        ).execute()
        files = response.get("files", [])

        if not files:
            return jsonify({"results": [], "message": "No supported documents found in folder."})

        for file in files:
            file_id = file["id"]
            name = file["name"]
            mime = file["mimeType"]
            link = file.get("webViewLink", "#")

            try:
                if mime == "application/vnd.google-apps.document":
                    request_dl = service.files().export_media(
                        fileId=file_id,
                        mimeType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                    ext = ".docx"
                else:
                    request_dl = service.files().get_media(fileId=file_id)
                    ext = SUPPORTED_MIME.get(mime, ".bin")

                buf = io.BytesIO()
                downloader = MediaIoBaseDownload(buf, request_dl)
                done = False
                while not done:
                    _, done = downloader.next_chunk()
                buf.seek(0)

                with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
                    tmp.write(buf.read())
                    tmp_path = tmp.name

                text = extract_text(tmp_path, ext)
                os.unlink(tmp_path)

                if not text.strip():
                    summary = "Could not extract text from this document."
                else:
                    summary = summarize_text(text, name)

                results.append({
                    "name": name,
                    "summary": summary,
                    "link": link,
                    "mime": mime,
                    "status": "success",
                })

            except Exception as e:
                results.append({
                    "name": name,
                    "summary": f"Error processing file: {str(e)}",
                    "link": link,
                    "mime": mime,
                    "status": "error",
                })

        return jsonify({"results": results})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/export/csv", methods=["POST"])
def export_csv():
    results = request.get_json(silent=True) or []
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["name", "summary", "link", "status"])
    writer.writeheader()
    for row in results:
        writer.writerow({k: row.get(k, "") for k in ["name", "summary", "link", "status"]})
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"summaries_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
    )


@app.route("/export/pdf", methods=["POST"])
def export_pdf():
    results = request.get_json(silent=True) or []
    pdf_bytes = generate_pdf_report(results)
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"summaries_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
    )


if __name__ == "__main__":
    os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")
    app.run(debug=True, port=5000)