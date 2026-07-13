import os
import io
import numpy as np
import tensorflow as tf
from flask import Flask, request, jsonify, render_template
from PIL import Image

app = Flask(__name__)

# Load Model
MODEL_PATH = "model_pisang.h5"
if os.path.exists(MODEL_PATH):
    model = tf.keras.models.load_model(MODEL_PATH)
    print("Model berhasil di-load.")
else:
    model = None
    print("WARNING: Model tidak ditemukan. Silakan jalankan train_model.py terlebih dahulu.")

# Load class names
class_names = []
if os.path.exists("class_names.txt"):
    with open("class_names.txt", "r") as f:
        class_names = [line.strip() for line in f.readlines()]
else:
    class_names = ['Mentah', 'Matang', 'Terlalu Matang'] # Default jika tidak ada

def preprocess_image(image):
    # Resize image ke ukuran yang diharapkan oleh MobileNetV2 (224x224)
    image = image.resize((224, 224)).convert("RGB")
    image = np.array(image) / 255.0  # Normalisasi pixel ke rentang 0-1
    image = np.expand_dims(image, axis=0)  # Menambahkan batch dimension
    return image

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({"error": "Model tidak ditemukan. Latih model terlebih dahulu."}), 500

    if "file" not in request.files:
        return jsonify({"error": "Tidak ada file gambar yang diunggah"}), 400

    file = request.files["file"]
    if file.filename == '':
        return jsonify({"error": "File kosong"}), 400

    try:
        image = Image.open(io.BytesIO(file.read()))
        image_tensor = preprocess_image(image)
        prediction = model.predict(image_tensor)
        predicted_class_index = np.argmax(prediction)
        
        predicted_class_name = class_names[predicted_class_index] if predicted_class_index < len(class_names) else str(predicted_class_index)
        
        return jsonify({"prediction": predicted_class_name.capitalize()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
