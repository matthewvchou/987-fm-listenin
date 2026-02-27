import os
import requests
from dotenv import load_dotenv

load_dotenv()
from flask import Flask, Response, render_template_string
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
auth = HTTPBasicAuth()

STREAM_URLS = {
    "aac": "https://playerservices.streamtheworld.com/api/livestream-redirect/987FMAAC.aac",
    "mp3": "https://playerservices.streamtheworld.com/api/livestream-redirect/987FM.mp3",
}

PORT = 8987

_password = os.environ.get("RADIO_PASSWORD")
if not _password:
    raise RuntimeError("RADIO_PASSWORD environment variable is not set.")
PASSWORD_HASH = generate_password_hash(_password)

HTML_PLAYER = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>987 FM Singapore</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #111;
      color: #fff;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      gap: 1.5rem;
    }
    h1 { font-size: 2rem; letter-spacing: 0.05em; }
    p  { color: #888; font-size: 0.85rem; }
    audio { width: 340px; }
  </style>
</head>
<body>
  <h1>987 FM</h1>
  <p>Singapore's No.1 Hit Music Station</p>
  <audio controls autoplay>
    <source src="/stream/aac" type="audio/aac">
    <source src="/stream/mp3" type="audio/mpeg">
    Your browser does not support audio streaming.
  </audio>
</body>
</html>"""


@auth.verify_password
def verify_password(username, password):
    return check_password_hash(PASSWORD_HASH, password)


def _proxy_stream(fmt: str):
    url = STREAM_URLS[fmt]
    content_types = {"aac": "audio/aac", "mp3": "audio/mpeg"}

    def generate():
        with requests.get(url, stream=True, timeout=15) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=4096):
                if chunk:
                    yield chunk

    return Response(generate(), content_type=content_types[fmt])


@app.route("/")
@auth.login_required
def index():
    return render_template_string(HTML_PLAYER)


@app.route("/stream/aac")
@auth.login_required
def stream_aac():
    return _proxy_stream("aac")


@app.route("/stream/mp3")
@auth.login_required
def stream_mp3():
    return _proxy_stream("mp3")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
