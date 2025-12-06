from flask import Flask, render_template, request, send_from_directory, redirect, url_for, jsonify, send_file
import os
from datetime import datetime
from pydub import AudioSegment
import json

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
METADATA_FILE = 'metadata.json'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Load or initialize metadata
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, 'r') as f:
        metadata = json.load(f)
else:
    metadata = {}

# Save metadata
def save_metadata():
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=4)

# Emoji map for sample titles
EMOJI_MAP = {
    "happy": "😊",
    "sad": "😢",
    "alarm": "⏰",
    "meeting": "📅",
    "music": "🎵",
    "love": "❤️",
    "idea": "💡",
    "work": "💼"
}

@app.route('/')
def index():
    files = sorted(os.listdir(app.config['UPLOAD_FOLDER']), reverse=True)
    notes = []
    for file in files:
        entry = metadata.get(file, {})
        title = entry.get('title', file.split('_')[0])
        emoji = EMOJI_MAP.get(title.lower(), "🔊")
        notes.append({
            'filename': file,
            'title': title,
            'timestamp': entry.get('timestamp', file.split('_')[1].replace('.webm', '')),
            'emoji': emoji
        })
    return render_template('index.html', notes=notes)

@app.route('/upload', methods=['POST'])
def upload():
    audio = request.files['audio']
    title = request.form.get('title', 'Untitled').replace(' ', '_')
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"{title}_{timestamp}.webm"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    audio.save(filepath)

    metadata[filename] = {
        'title': title,
        'timestamp': timestamp
    }
    save_metadata()

    return 'success'

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/delete/<filename>', methods=['POST'])
def delete(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    if filename in metadata:
        del metadata[filename]
        save_metadata()
    return redirect(url_for('index'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    results = []
    for file, info in metadata.items():
        if query in info.get('title', '').lower():
            emoji = EMOJI_MAP.get(info.get('title', '').lower(), "🔊")
            results.append({
                'filename': file,
                'title': info.get('title'),
                'timestamp': info.get('timestamp'),
                'emoji': emoji
            })
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)
