# PROJECT SAMVAAD

## Digital Public Infrastructure & Edge AI Communication Framework for Indian Sign Language (ISL)

SAMVAAD is a bidirectional communication prototype designed to reduce communication barriers between Deaf citizens and public-service providers.

The MVP connects:

**Indian Sign Language (ISL) ↔ Text ↔ Speech**

It provides two interaction modes:

- **Citizen Mode:** ISL → Text → Speech
- **Provider Mode:** Speech/Text → ISL representation

The project is designed around the vision presented in the project proposal: making routine public-service interactions more accessible without depending on a human interpreter for every interaction.

---

## 1. Problem

Communication at public-service counters can become difficult when a Deaf citizen and a hearing service provider do not share a common communication method.

SAMVAAD addresses this by providing a software communication bridge between:

```text
Deaf Citizen
    │
    │ ISL
    ▼
SAMVAAD
    │
    ├── Text
    └── Speech
    │
    ▼
Service Provider
```

and the reverse direction:

```text
Service Provider
    │
    ├── Speech
    └── Text
    │
    ▼
SAMVAAD
    │
    │ ISL Gloss / Sign Representation
    ▼
Deaf Citizen
```

---

# 2. Current MVP

The current implementation focuses on demonstrating the complete bidirectional workflow rather than claiming production-level ISL translation.

### Provider Mode

```text
Speech / Text
      ↓
Speech-to-Text (for voice input)
      ↓
Text
      ↓
ISL Gloss Mapping
      ↓
Sign Representation
```

### Citizen Mode

```text
Camera
   ↓
MediaPipe Hands
   ↓
Hand Landmarks
   ↓
Prototype Gesture Recognition
   ↓
Text Label
   ↓
Speech
```

The Citizen Mode currently uses a small prototype vocabulary because the project does not yet contain a trained ISL recognition model or a large ISL dataset.

---

# 3. Features

## Provider Mode

- Text input
- Browser speech recognition
- Speech-to-text conversion
- ISL gloss mapping
- Result display
- Demo vocabulary
- Conversion logging
- Clear input
- Browser-compatible speech interaction

Example:

```text
Provider says:
"Please wait"

SAMVAAD:
Speech → Text → PLEASE → WAIT
```

Another example:

```text
Provider types:
"Hello"

SAMVAAD:
HELLO
```

---

## Citizen Mode

- Browser camera access
- Live MediaPipe hand tracking
- 21 hand landmarks
- Prototype gesture recognition
- Manual recognition
- Auto recognition
- Recognition stability check
- Text result
- Text-to-speech result
- Quick Demo buttons
- On-screen hand landmark visualization

Current prototype mappings:

| Gesture | Output |
|---|---|
| Open Palm | HELLO |
| Thumbs Up | YES |
| Thumbs Down | NO |
| Victory | HELP |
| Pointing Up | DOCTOR |
| Closed Fist | WAIT |

These mappings are **prototype demonstration mappings**, not a complete ISL model.

---

# 4. Architecture

```text
                         PROJECT SAMVAAD
                                │
                 ┌──────────────┴──────────────┐
                 │                             │
          CITIZEN MODE                   PROVIDER MODE
                 │                             │
              Camera                    Microphone / Text
                 │                             │
        MediaPipe Hands                    STT / Text
                 │                             │
          Hand Landmarks                      Text
                 │                             │
      Gesture Recognition             ISL Gloss Mapping
                 │                             │
               ISL Label                 Sign Repository
                 │                             │
               Text                    Sign Representation
                 │
                TTS
                 │
               Speech
```

---

# 5. Technology Stack

## Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Font Awesome
- Browser Media APIs
- Browser Speech Recognition
- Browser Speech Synthesis

## Backend

- Python
- Django 4.2
- SQLite

## Computer Vision

- MediaPipe Hands
- OpenCV
- NumPy

## Speech

- SpeechRecognition
- Browser Speech Recognition
- gTTS / pyttsx3 dependencies retained for future/local speech integration

## Translation / NLP Support

- `deep-translator`
- Extensible text-to-gloss mapping

---

# 6. Project Structure

```text
Samvaad/
│
├── manage.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── samvaad_site/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── samvaad/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── gesture_engine.py
│
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── citizen.html
│   ├── provider.html
│   └── provider_result.html
│
├── data/
│   ├── gesture_templates.json
│   └── README.md
│
├── signs/
│   └── README.md
│
├── static/
└── media/
```

---

# 7. Backend Components

## `samvaad/views.py`

Contains the Django request handlers for:

- Home page
- Citizen Mode
- Provider Mode
- Text-to-ISL conversion
- Speech processing
- Gesture recognition
- Gesture logging
- Health check

## `samvaad/models.py`

Contains the `Conversion` model used to record demo interactions.

Fields:

```text
mode
input_text
output_text
created_at
```

## `samvaad/gesture_engine.py`

Contains the lightweight landmark-processing and template-recognition utilities.

The module can:

1. Decode camera images.
2. Detect a hand using MediaPipe.
3. Extract 21 hand landmarks.
4. Normalize landmark coordinates.
5. Store gesture templates.
6. Compare new samples against stored templates.

---

# 8. Installation

## Requirements

Recommended:

- Windows 10/11
- Python 3.11 or compatible Python version
- Microsoft Edge or Google Chrome
- Webcam
- Microphone

A stable internet connection is useful during development because browser speech recognition and CDN-hosted MediaPipe assets may require network access.

---

## Step 1 — Open the project

```powershell
cd C:\path\to\Samvaad
```

Example:

```powershell
cd C:\Users\PALEM\OneDrive\Documents\Samvaad
```

---

## Step 2 — Create a virtual environment

```powershell
python -m venv venv
```

---

## Step 3 — Activate it

### PowerShell

```powershell
venv\Scripts\Activate.ps1
```

### Command Prompt

```cmd
venv\Scripts\activate
```

You should see:

```text
(venv)
```

at the beginning of the terminal prompt.

---

# 9. Install Dependencies

Run:

```powershell
pip install -r requirements.txt
```

If `pip` needs to be upgraded:

```powershell
python -m pip install --upgrade pip
```

Then run the requirements installation again.

---

# 10. Initialize the Database

This step is required before using Provider Mode.

Run:

```powershell
python manage.py makemigrations
```

Then:

```powershell
python manage.py migrate
```

You should see migration messages ending in `OK`.

The SQLite database is used for storing conversion/demo history.

---

# 11. Start the Server

Run:

```powershell
python manage.py runserver
```

You should see:

```text
Starting development server at http://127.0.0.1:8000/
```

Open:

```text
http://127.0.0.1:8000/
```

---

# 12. Application Routes

| Route | Purpose |
|---|---|
| `/` | SAMVAAD home page |
| `/citizen/` | Citizen Mode |
| `/provider/` | Provider Mode |
| `/provider/text-to-isl/` | Text-to-ISL conversion |
| `/provider/speak/` | Speech processing endpoint |
| `/citizen/recognize/` | Gesture recognition endpoint |
| `/citizen/train/` | Gesture template training endpoint |
| `/health/` | Backend health check |
| `/admin/` | Django administration |

---

# 13. How to Demonstrate Provider Mode

## Text workflow

1. Open **Provider Mode**.
2. Type:

```text
hello
```

3. Click **Convert to ISL**.
4. SAMVAAD generates:

```text
HELLO
```

Try:

```text
yes
no
thank you
help
water
doctor
wait
please wait
I need help
where is the doctor
```

For example:

```text
please wait
```

becomes:

```text
PLEASE → WAIT
```

---

## Speech workflow

1. Open **Provider Mode**.
2. Click **Start Speaking**.
3. Allow microphone access.
4. Speak a short sentence.
5. Browser Speech Recognition converts the voice to text.
6. SAMVAAD sends the recognized text through the ISL gloss mapping.
7. The resulting gloss is displayed.

For best compatibility, use:

- Microsoft Edge
- Google Chrome

---

# 14. How to Demonstrate Citizen Mode

1. Open:

```text
http://127.0.0.1:8000/citizen/
```

2. Click **Start Camera**.
3. Allow camera permission.
4. Keep one hand clearly visible.
5. The MediaPipe landmark overlay should appear.
6. Use **Recognize Gesture** for one recognition.
7. Or enable **Auto Recognize** for continuous recognition.

Current prototype gestures:

```text
Open Palm       → HELLO
Thumbs Up       → YES
Thumbs Down     → NO
Victory         → HELP
Pointing Up     → DOCTOR
Closed Fist     → WAIT
```

Click **Speak Result** to hear the recognized label.

---

# 15. Camera Tips

For more stable recognition:

- Use good lighting.
- Keep only one hand in view.
- Keep the entire hand inside the camera frame.
- Avoid very dark backgrounds.
- Avoid rapid hand movement.
- Keep the hand approximately 30–70 cm from the camera.
- Make the intended gesture clearly.
- For thumbs-up/down, keep the other four fingers folded.
- For pointing, extend only the index finger.
- For victory, extend index and middle fingers.

The prototype is sensitive to camera angle and hand orientation because it is not a trained production classifier.

---

# 16. Provider Sign Repository

The project includes a `signs/` directory.

The intended future structure is:

```text
signs/
├── HELLO.mp4
├── YES.mp4
├── NO.mp4
├── THANK_YOU.mp4
├── HELP.mp4
├── WATER.mp4
├── DOCTOR.mp4
└── WAIT.mp4
```

Only use **licensed or self-created ISL media**.

The current MVP produces ISL gloss tokens. The repository can later be connected to actual ISL images/videos or a sign-animation system.

---

# 17. Why There Is No Full ISL AI Model Yet

The current project does **not** contain a trained ISL dataset or production-grade ISL classification model.

Therefore, the Citizen Mode uses:

```text
MediaPipe
   ↓
21 hand landmarks
   ↓
Prototype gesture logic
   ↓
Demo vocabulary
```

This is intentional for the MVP.

A production implementation should replace the prototype recognizer with a trained model using an appropriately licensed ISL dataset.

Possible future architecture:

```text
Camera
  ↓
MediaPipe
  ↓
Landmarks
  ↓
Temporal Feature Extraction
  ↓
Trained ISL Classifier
  ↓
ISL Gloss
  ↓
Text
  ↓
TTS
```

---

# 18. Limitations

The current MVP has several known limitations.

### ISL recognition

- Limited vocabulary.
- Prototype gesture mapping.
- Not a complete ISL translation system.
- Static/isolated gesture recognition rather than continuous sentence-level ISL recognition.
- Performance depends on camera conditions.
- Does not represent all ISL grammar.

### Speech

- Browser speech recognition availability depends on the browser.
- Internet/browser service availability may affect speech recognition.
- Accents and background noise can affect transcription.

### Sign output

- Current provider output is primarily an ISL gloss sequence.
- A complete sign repository/media layer is still extensible rather than a complete national ISL library.
- Actual ISL media must be appropriately licensed.

### Deployment

The current configuration is intended for a development/demo environment and should not be treated as a production deployment configuration.

---

# 19. Troubleshooting

## Error: `no such table: samvaad_conversion`

Run:

```powershell
python manage.py makemigrations
python manage.py migrate
```

Then restart:

```powershell
python manage.py runserver
```

---

## Camera does not start

Check:

1. Browser camera permission.
2. Windows camera privacy settings.
3. Another application is not using the webcam.
4. Use `http://127.0.0.1:8000/`.
5. Try Microsoft Edge or Google Chrome.

---

## Microphone does not work

Check:

1. Browser microphone permission.
2. Windows microphone permissions.
3. Correct microphone selected in Windows.
4. Use Edge or Chrome.
5. Speak clearly and wait for the recognition result.

---

## Gesture says UNKNOWN

Make sure:

- One hand is visible.
- Hand is inside the frame.
- Lighting is adequate.
- Gesture is held steadily.
- Gesture matches one of the six prototype mappings.

---

## MediaPipe does not load

The browser needs access to the MediaPipe JavaScript assets used by the application.

Check your internet connection and browser console for JavaScript errors.

---

# 20. Security and Production Notes

This project is currently an MVP.

Before production deployment:

- Move secrets to environment variables.
- Disable Django `DEBUG`.
- Configure secure `ALLOWED_HOSTS`.
- Use HTTPS.
- Add authentication and authorization where required.
- Add CSRF/security hardening.
- Use a production WSGI/ASGI server.
- Replace SQLite with an appropriate production database if required.
- Add structured logging.
- Validate uploaded media.
- Add rate limiting.
- Review privacy requirements for camera/audio processing.
- Obtain appropriate consent before recording or processing user data.
- Use licensed ISL datasets and sign media.

---

# 21. Future Enhancements

## Phase 1 — Better ISL Recognition

- Collect/obtain a licensed ISL dataset.
- Train a real gesture classifier.
- Add temporal sequence recognition.
- Support continuous signing.
- Improve robustness to different users and camera angles.

## Phase 2 — Better ISL Output

- Expand ISL vocabulary.
- Add licensed sign videos/images.
- Add sentence-level ISL gloss generation.
- Add sign sequencing based on ISL grammar.

## Phase 3 — Public-Service Integration

Target domains:

- Healthcare
- Banking
- Government
- Education

Examples:

```text
Healthcare:
Registration → Triage → Doctor

Banking:
KYC → Account → Transaction → Support

Government:
Office → Application → Status → Service

Education:
Classroom → Learning → Exam
```

## Phase 4 — Edge Deployment

- Optimize the recognition model for local execution.
- Reduce latency.
- Reduce cloud dependence.
- Package the system as a Progressive Web App or kiosk application.
- Integrate with public-service systems through APIs.

---

# 22. Project Demonstration Flow

The recommended presentation/demo flow is:

### Demo 1 — Provider → Citizen

```text
Provider speaks:
"Please wait"

        ↓

Speech Recognition

        ↓

"Please wait"

        ↓

ISL Gloss Mapping

        ↓

PLEASE → WAIT

        ↓

Sign Representation
```

### Demo 2 — Citizen → Provider

```text
Citizen shows:
Open Palm

        ↓

Camera

        ↓

MediaPipe Hand Landmarks

        ↓

Gesture Recognition

        ↓

HELLO

        ↓

Text

        ↓

Speech
```

This demonstrates the project's core **two-way communication** concept.

---

# 23. What to Say About the Current MVP

Use the following technical description:

> SAMVAAD is a bidirectional communication MVP connecting ISL, text and speech. The provider side supports speech/text input and ISL gloss mapping, while the citizen side uses MediaPipe-based hand landmark detection and a lightweight prototype gesture-recognition layer to demonstrate ISL-to-text-to-speech communication. The recognition layer is modular and can later be replaced by a trained ISL model and expanded sign repository.

Do **not** claim:

> "SAMVAAD currently translates all Indian Sign Language."

The current implementation is a limited prototype.

---

# 24. Relationship to the Existing Translator

The original Speech-to-Text / Text-to-Speech translator is treated as a **communication component**, not as the complete SAMVAAD project.

SAMVAAD extends the concept:

```text
Existing Translator
        │
        ├── Speech → Text
        └── Text → Speech
                │
                ▼
            SAMVAAD
                │
       ┌────────┴────────┐
       │                 │
     ISL → Text       Text → ISL
       │                 │
      TTS           Sign Repository
```

This allows the existing work to be reused while adding the accessibility-focused ISL communication layer.

---

# 25. Status

### Current MVP

- [x] SAMVAAD web interface
- [x] Citizen Mode
- [x] Provider Mode
- [x] Text input
- [x] Speech input
- [x] Speech-to-text workflow
- [x] ISL gloss mapping
- [x] MediaPipe hand detection
- [x] Hand landmark visualization
- [x] Prototype gesture recognition
- [x] Auto recognition
- [x] Text-to-speech output
- [x] SQLite conversion logging
- [x] Health endpoint
- [x] Extensible sign repository structure

### Future

- [ ] Production-trained ISL recognition model
- [ ] Continuous ISL sentence recognition
- [ ] Large licensed ISL vocabulary
- [ ] Complete sign media repository
- [ ] Advanced ISL grammar/NLP
- [ ] Offline/edge deployment optimization
- [ ] Public-service API integration
- [ ] Production security and deployment

---

# 26. License

Add the project's chosen license here before public distribution.

Do not redistribute third-party datasets, ISL videos, images, APIs, or libraries outside their respective licenses.

---

## SAMVAAD

**ISL ↔ Text ↔ Speech**

A prototype for accessible, bidirectional communication at public-service points.
