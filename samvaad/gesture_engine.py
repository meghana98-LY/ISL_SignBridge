"""
Lightweight landmark-based gesture prototype.

This is deliberately NOT presented as a full ISL model.
It uses MediaPipe Hands to extract 21 landmarks and a nearest-template
classifier. Users can capture their own ISL examples in Training Mode.
"""

import base64
import json
import math
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_FILE = BASE_DIR / "data" / "gesture_templates.json"

mp_hands = getattr(getattr(mp, 'solutions', None), 'hands', None)

def _ensure_store():
    TEMPLATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE_FILE.exists():
        TEMPLATE_FILE.write_text("{}", encoding="utf-8")

def normalize_landmarks(landmarks):
    pts = np.array([[p.x, p.y, p.z] for p in landmarks], dtype=np.float32)
    # Translate wrist to origin.
    pts = pts - pts[0]
    scale = np.max(np.linalg.norm(pts[:, :2], axis=1))
    if scale < 1e-6:
        return None
    pts = pts / scale
    return pts.flatten()

def extract_landmarks_from_bytes(image_bytes):
    if mp_hands is None:
        return None
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        return None
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    with mp_hands.Hands(
        static_image_mode=True,
        max_num_hands=1,
        min_detection_confidence=0.5
    ) as hands:
        result = hands.process(rgb)
    if not result.multi_hand_landmarks:
        return None
    return normalize_landmarks(result.multi_hand_landmarks[0].landmark)

def _distance(a, b):
    return math.sqrt(float(np.mean((np.array(a) - np.array(b)) ** 2)))

def load_templates():
    _ensure_store()
    try:
        return json.loads(TEMPLATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_template(label, vector):
    data = load_templates()
    data.setdefault(label.upper(), []).append(vector.tolist())
    TEMPLATE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return len(data[label.upper()])

def predict(vector, threshold=0.28):
    data = load_templates()
    best_label = None
    best_distance = float("inf")
    for label, samples in data.items():
        for sample in samples:
            d = _distance(vector, sample)
            if d < best_distance:
                best_distance = d
                best_label = label
    if best_label is None or best_distance > threshold:
        return None, best_distance
    return best_label, best_distance

def decode_data_url(data_url):
    if "," in data_url:
        data_url = data_url.split(",", 1)[1]
    return base64.b64decode(data_url)
