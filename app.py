from flask import Flask, render_template, request, send_file, redirect, url_for
import yt_dlp
import os
import uuid
import threading
import time

app = Flask(__name__)
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

recent_downloads = []

def delete_file_later(file_path, delay=60):
    def delete_file():
        time.sleep(delay)
        if os.path.exists(file_path):
            os.remove(file_path)
    threading.Thread(target=delete_file).start()

def download_video(url, format_choice):
    unique_id = str(uuid.uuid4())
    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_FOLDER}/{unique_id}.%(ext)s',
    }

    if format_choice == "audio":
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    else:
        ydl_opts['format'] = 'bestvideo+bestaudio/best'

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info_dict)
        if format_choice == "audio":
            filename = filename.rsplit(".", 1)[0] + ".mp3"
        recent_downloads.insert(0, {"name": info_dict.get("title","Video"), "file": filename})
        if len(recent_downloads) > 5:
            recent_downloads.pop()
    return filename

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        format_choice = request.form.get("format")
        try:
            filename = download_video(url, format_choice)
            delete_file_later(filename)
            return send_file(filename, as_attachment=True)
        except Exception as e:
            return render_template("index.html", error=str(e), recent_downloads=recent_downloads)
    return render_template("index.html", error=None, recent_downloads=recent_downloads)

if __name__ == "__main__":
    app.run(debug=True)