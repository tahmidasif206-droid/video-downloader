from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)  # সব জায়গা থেকে রিকোয়েস্ট আসতে দেবে (তোমার Netlify সাইট সহ)


@app.route("/")
def home():
    return jsonify({"status": "Backend is running"})


@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json()
    url = data.get("url", "").strip()

    if not url:
        return jsonify({"error": "URL দাওনি"}), 400

    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        formats = []
        for f in info.get("formats", []):
            # শুধু ভিডিও/অডিও আছে এমন ফরম্যাটগুলো নেই
            if f.get("url"):
                formats.append({
                    "format_id": f.get("format_id"),
                    "ext": f.get("ext"),
                    "resolution": f.get("format_note") or f.get("resolution") or "audio",
                    "filesize": f.get("filesize"),
                    "url": f.get("url"),
                })

        result = {
            "title": info.get("title"),
            "thumbnail": info.get("thumbnail"),
            "source": info.get("extractor"),
            "formats": formats,
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
