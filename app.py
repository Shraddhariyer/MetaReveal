from flask import Flask, render_template, request, send_from_directory
import os

from utils.risk_detector import analyze_metadata_risk
from utils.image_meta import extract_image_metadata
from utils.pdf_meta import extract_pdf_metadata
from utils.hash_utils import calculate_file_hashes
from utils.cleaner import remove_image_metadata, remove_pdf_metadata

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ensure folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# 🏠 HOME
@app.route('/')
def home():
    return render_template("index.html")


# 🔍 ANALYZE
@app.route('/analyze', methods=['POST'])
def analyze():
    file = request.files.get('file')

    if not file or file.filename == "":
        return "No file uploaded"

    filename = file.filename
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    # 🔐 Hashes
    hashes = calculate_file_hashes(filepath)

    # 📄 Detect file type
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        metadata = extract_image_metadata(filepath)

    elif filename.lower().endswith('.pdf'):
        metadata = extract_pdf_metadata(filepath)

    else:
        metadata = {"error": "Unsupported file type"}

    # ⚠️ Risk analysis
    risk = analyze_metadata_risk(metadata)

    return render_template(
        "result.html",
        metadata=metadata,
        risk=risk,
        hashes=hashes
    )


# 🧼 CLEAN METADATA
@app.route('/clean', methods=['POST'])
def clean_file():
    file = request.files.get('file')

    if not file or file.filename == "":
        return "No file uploaded"

    filename = file.filename
    input_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    cleaned_filename = "cleaned_" + filename
    output_path = os.path.join(app.config["UPLOAD_FOLDER"], cleaned_filename)

    file.save(input_path)

    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        remove_image_metadata(input_path, output_path)

    elif filename.lower().endswith('.pdf'):
        remove_pdf_metadata(input_path, output_path)

    else:
        return "Unsupported file type"

    # ✅ send only filename (NOT full path)
    return render_template("clean_result.html", file=cleaned_filename)


# ⬇ DOWNLOAD ROUTE (VERY IMPORTANT)
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)


# ▶ RUN
if __name__ == "__main__":
    app.run(debug=True)