from flask import Flask, render_template, request, jsonify
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import os
import cv2

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# OCR for image
def ocr_image(image_path):
    return pytesseract.image_to_string(Image.open(image_path))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files['file']
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    # Send processing feedback
    progress = {'status': 'Uploading file...', 'step': 1}
    
    # Check if PDF or image and process accordingly
    if file.filename.lower().endswith(".pdf"):
        images = convert_from_path(path)
        text_data = ""
        progress['status'] = 'Processing PDF pages...'
        progress['step'] = 2
        yield jsonify(progress)

        for i, img in enumerate(images):
            img_path = os.path.join(UPLOAD_FOLDER, f"page_{i}.jpg")
            img.save(img_path, "JPEG")
            text_data += ocr_image(img_path) + "\n"
    else:
        progress['status'] = 'Processing image file...'
        progress['step'] = 2
        yield jsonify(progress)
        text_data = ocr_image(path)

    # Convert extracted text into table (dummy data as example)
    students = []
    for line in text_data.split("\n"):
        if line.strip():
            students.append({"name": line.strip(), "subjects":["BEE","Maths","Mechanics"]})

    progress['status'] = 'Processing complete.'
    progress['step'] = 3
    yield jsonify(progress)

    return jsonify({"students": students})

if __name__ == "__main__":
    app.run(debug=True, port=5050)
