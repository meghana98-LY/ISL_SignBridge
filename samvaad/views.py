import json
import os
import tempfile

import speech_recognition as sr
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from gtts import gTTS
from deep_translator import GoogleTranslator

from .forms import TextInputForm
from .models import Conversion
from .gesture_engine import (
    extract_landmarks_from_bytes,
    predict,
    save_template,
    load_templates,
    decode_data_url,
)

# Small, explicit MVP vocabulary. Add more phrases as the sign repository grows.
SIGN_MAP = {
    "hello": ["HELLO"],
    "hi": ["HELLO"],
    "yes": ["YES"],
    "no": ["NO"],
    "thank you": ["THANK_YOU"],
    "thanks": ["THANK_YOU"],
    "help": ["HELP"],
    "water": ["WATER"],
    "doctor": ["DOCTOR"],
    "wait": ["WAIT"],
    "please wait": ["PLEASE", "WAIT"],
    "i need help": ["I", "NEED", "HELP"],
    "where is the doctor": ["WHERE", "DOCTOR"],
}

# Retained emoji fallback dictionary
EMOJI_MAP = {
    "HELLO": "👋",
    "YES": "👍",
    "NO": "👎",
    "THANK_YOU": "🙏",
    "HELP": "🆘",
    "WATER": "💧",
    "DOCTOR": "🩺",
    "WAIT": "✋",
    "PLEASE": "🤲",
    "I": "🧑",
    "NEED": "☝️",
    "WHERE": "📍",
}

MAP_FILE = os.path.join(settings.BASE_DIR, "samvaad", "data", "sign_video_map.json")

def _load_sign_video_map():
    if os.path.exists(MAP_FILE):
        try:
            with open(MAP_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def _build_sign_objects(signs):
    video_map = _load_sign_video_map()
    signs_dir = os.path.join(settings.BASE_DIR, "signs")
    
    sign_objects = []
    for sign in signs:
        video_filename = video_map.get(sign, f"{sign}.mp4")
        video_filepath = os.path.join(signs_dir, video_filename)
        has_video = os.path.exists(video_filepath)
        video_url = f"{settings.STATIC_URL}signs/{video_filename}" if has_video else None
        emoji = EMOJI_MAP.get(sign, "🤟")
        
        sign_objects.append({
            "token": sign,
            "label": sign.replace("_", " "),
            "video_filename": video_filename,
            "video_url": video_url,
            "has_video": has_video,
            "emoji": emoji,  # Retained emoji fallback
        })
    return sign_objects

def _text_to_signs(text):
    words = [word.strip("?!.,;:") for word in text.lower().split()]
    words = [word for word in words if word]
    signs = []
    longest = max(len(key.split()) for key in SIGN_MAP)
    i = 0
    while i < len(words):
        for end in range(min(i + longest, len(words)), i, -1):
            match = SIGN_MAP.get(" ".join(words[i:end]))
            if match:
                signs.extend(match)
                i = end
                break
        else:
            signs.append(words[i].upper())
            i += 1
    return signs

def home(request):
    return render(request, "home.html")

def provider(request):
    return render(request, "provider.html", {"form": TextInputForm()})

def text_to_isl(request):
    if request.method != "POST":
        return redirect("samvaad:provider")
    form = TextInputForm(request.POST)
    if not form.is_valid():
        return render(request, "provider.html", {"form": form})
    text = form.cleaned_data["text"].strip()
    signs = _text_to_signs(text)
    gloss = " → ".join(signs)
    sign_objects = _build_sign_objects(signs)
    Conversion.objects.create(mode="provider", input_text=text, output_text=gloss)
    return render(request, "provider_result.html", {
        "text": text,
        "gloss": gloss,
        "signs": signs,
        "sign_objects": sign_objects,
    })

def text_to_isl_api(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        text = str(payload.get("text", "")).strip()
    except Exception:
        text = request.POST.get("text", "").strip()
    if not text:
        return JsonResponse({"ok": False, "error": "Text is required."}, status=400)
    signs = _text_to_signs(text)
    gloss = " → ".join(signs)
    sign_objects = _build_sign_objects(signs)
    Conversion.objects.create(mode="provider", input_text=text, output_text=gloss)
    return JsonResponse({
        "ok": True,
        "text": text,
        "gloss": gloss,
        "signs": signs,
        "sign_objects": sign_objects,
    })

def provider_speak(request):
    """
    Legacy backend STT endpoint retained for uploaded WAV-compatible audio.
    The web UI uses browser SpeechRecognition first because browser MediaRecorder
    commonly produces WebM/Opus, which SpeechRecognition.AudioFile cannot read.
    """
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    audio_file = request.FILES.get("audio")
    if not audio_file:
        return JsonResponse({"ok": False, "error": "No audio received."}, status=400)
    recognizer = sr.Recognizer()
    temp_path = None
    try:
        suffix = os.path.splitext(audio_file.name)[1] or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            for chunk in audio_file.chunks():
                temp.write(chunk)
            temp_path = temp.name
        with sr.AudioFile(temp_path) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language="en-IN")
        signs = _text_to_signs(text)
        gloss = " → ".join(signs)
        Conversion.objects.create(mode="provider", input_text=text, output_text=gloss)
        return JsonResponse({"ok": True, "text": text, "gloss": gloss, "signs": signs})
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=500)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

def citizen(request):
    return render(request, "citizen.html", {
        "template_labels": sorted(load_templates().keys())
    })

def recognize_gesture(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    image = request.POST.get("image")
    if not image:
        return JsonResponse({"ok": False, "error": "No image received."}, status=400)
    try:
        vector = extract_landmarks_from_bytes(decode_data_url(image))
        if vector is None:
            return JsonResponse({"ok": True, "detected": False, "message": "No hand detected."})
        label, distance = predict(vector)
        if label:
            Conversion.objects.create(mode="citizen", input_text=label, output_text=label)
            return JsonResponse({
                "ok": True,
                "detected": True,
                "label": label,
                "confidence": round(max(0.0, 1.0 - distance), 2),
            })
        return JsonResponse({
            "ok": True,
            "detected": True,
            "label": None,
            "message": "Hand detected, but no trained sign matched.",
            "distance": round(distance, 4),
        })
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=500)

def train_gesture(request):
    if request.method != "POST":
        return redirect("samvaad:citizen")
    image = request.POST.get("image")
    label = request.POST.get("label", "").strip().upper()
    if not image or not label:
        return JsonResponse({"ok": False, "error": "Image and label are required."}, status=400)
    try:
        vector = extract_landmarks_from_bytes(decode_data_url(image))
        if vector is None:
            return JsonResponse({"ok": False, "error": "No hand detected. Keep one hand clearly visible."})
        count = save_template(label, vector)
        return JsonResponse({"ok": True, "label": label, "samples": count})
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=500)

def log_citizen_conversion(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        label = str(payload.get("label", "")).strip()
        if label:
            Conversion.objects.create(mode="citizen", input_text=label, output_text=label)
        return JsonResponse({"ok": True})
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)

def health(request):
    return JsonResponse({"status": "ok", "service": "SAMVAAD MVP"})
