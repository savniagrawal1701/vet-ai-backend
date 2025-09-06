from flask import Flask, request, jsonify
from PIL import Image
import io, random, os, json

app = Flask(__name__)

# Heuristic "dummy model" - uses temperature and symptoms to guess likely disease.
# This is NOT a trained model. Replace with a real PyTorch model later.
classes = ["Healthy", "Foot-and-mouth", "Mastitis", "Lumpy Skin Disease"]

def heuristic_predict(temperature, symptoms, img_bytes):
    """Simple rule-based predictor for demo/testing purposes."""
    # try parse temperature to float
    try:
        temp = float(temperature) if temperature is not None and temperature!='' else None
    except:
        temp = None

    # simple rules (for demo only)
    if temp is not None and temp >= 40.0:
        # high fever -> could be Foot-and-mouth or Lumpy Skin Disease
        if "Foot Swelling" in symptoms or "Lameness" in symptoms:
            return "Foot-and-mouth"
        if "Watery/Cloudy Eyes" in symptoms or "Loss of Appetite" in symptoms:
            return "Lumpy Skin Disease"
        return random.choice(["Foot-and-mouth","Lumpy Skin Disease"])
    if "Fever" in symptoms and "Loss of Appetite" in symptoms:
        return "Mastitis"
    if "Lameness" in symptoms:
        return "Foot-and-mouth"
    # fallback: small chance healthy
    return random.choice(classes)

@app.route("/predict", methods=["POST"])
def predict():
    if 'file' not in request.files:
        return jsonify({"error":"No file uploaded"}), 400
    file = request.files['file']
    temp = request.form.get('temperature', '')
    symptoms_raw = request.form.get('symptoms', '[]')
    try:
        symptoms = json.loads(symptoms_raw)
    except:
        symptoms = []
    img_bytes = file.read()
    # quick check: ensure it's an image
    try:
        Image.open(io.BytesIO(img_bytes))
    except Exception as e:
        return jsonify({"error":"Uploaded file is not a valid image."}), 400

    pred = heuristic_predict(temp, symptoms, img_bytes)
    return jsonify({"prediction": pred, "temperature": temp, "symptoms": symptoms})

@app.route("/", methods=["GET"])
def root():
    return "Vet AI Backend (dummy model) - POST image to /predict"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
