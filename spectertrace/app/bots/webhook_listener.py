from flask import Flask, request
from app.core.facemap import extract_face_vector

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def receive_image():
    file = request.files['image']
    file.save("temp.jpg")
    vector = extract_face_vector("temp.jpg")
    return {"embedding": vector.tolist()}