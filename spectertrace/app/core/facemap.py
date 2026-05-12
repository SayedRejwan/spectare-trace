from insightface.app import FaceAnalysis
import cv2

model = FaceAnalysis(name='buffalo_l')
model.prepare(ctx_id=0)

def extract_face_vector(image_path):
    img = cv2.imread(image_path)
    faces = model.get(img)
    return faces[0].embedding if faces else None