<<<<<<< HEAD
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
=======
# SignBridge 🤝

## AI-Powered Bidirectional Indian Sign Language Communication Platform

> **ISL ↔ Text ↔ Speech**

SignBridge is an accessibility-focused communication platform designed to bridge the communication gap between **Deaf citizens and public-service providers**.

The system connects **Indian Sign Language (ISL), text, and speech** to enable two-way communication in:

-  Healthcare
-  Banking
-  Government Services
-  Education

The goal of SignBridge is to make public-service interactions more accessible **without always requiring a human interpreter**.

---

#  Problem Statement

## Digital Public Infrastructure & Edge AI Communication Framework for Indian Sign Language (ISL) Mainstreaming

Communication can become a major barrier for Deaf citizens when accessing essential public services.

According to the figures used in this project:

- Approximately **18 million Deaf citizens** are estimated by NAD.
- There are **fewer than 300 certified ISL interpreters**.
- This creates a significant service-access gap.

### Areas Affected

| Sector | Examples |
|---|---|
|  Healthcare | Registration, Triage, Consultation |
|  Banking | KYC, Transactions, Customer Support |
|  Government | Government Offices, Panchayat Services |
|  Education | Classrooms, Learning, Examinations |

## Limitations of Existing Solutions

###  Cloud Dependency

Solutions that depend heavily on cloud processing may become difficult to use when internet connectivity is poor.

###  Installation Friction

Requiring users to install a dedicated application creates additional barriers at public-service counters.

###  One-Way Communication

A system that supports only one direction of communication does not provide a natural conversation between a Deaf citizen and a hearing service provider.

> **The problem is not only translation. It is the absence of accessibility at the point of service.**

---

#  Our Solution

SignBridge provides a **bidirectional communication framework** connecting:

```text
Indian Sign Language
          ↕
        Text
          ↕
       Speech
```

The system provides two communication modes:

```text
Citizen Mode
ISL → Text → Speech
```

```text
Provider Mode
Speech / Text → ISL
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
```

---

<<<<<<< HEAD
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
=======
#  Citizen Mode

## ISL → Text → Speech

Citizen Mode allows a Deaf citizen to communicate with a hearing service provider using Indian Sign Language.

### Complete Workflow
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627

```text
Camera
   ↓
<<<<<<< HEAD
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
=======
Video Frames
   ↓
MediaPipe
   ↓
Landmark Extraction
   ↓
Edge AI
   ↓
LSTM
   ↓
Sign Recognition
   ↓
Text
   ↓
TTS
   ↓
Speech Output
```

---

#  Step 1 — Camera Captures ISL

The user performs an Indian Sign Language gesture in front of the camera.

The camera continuously captures the signing as a sequence of video frames.

```text
User performs ISL
        ↓
      Camera
        ↓
   Video Frames
```

The raw camera frames are not directly converted into text.

They first need to be processed to extract meaningful features.

---

# 🎞️ Step 2 — Video Frame Processing

The captured video consists of a sequence of frames.

Each frame contains information about:

- Hand position
- Face position
- Body position
- Movement
- Gesture

The frames are processed sequentially because sign language can depend on movement over time.

```text
Frame 1
   ↓
Frame 2
   ↓
Frame 3
   ↓
Frame 4
   ↓
Frame 5
```

---

#  Step 3 — MediaPipe Landmark Detection

**MediaPipe** is used to detect important landmarks from the captured frames.

The system can extract:

- ✋ Hand landmarks
- 🙂 Face landmarks
- 🧍 Body/Pose landmarks

```text
Video Frame
     ↓
 MediaPipe
     ↓
Hand / Face / Body Landmarks
     ↓
Numerical Coordinates
```

The landmarks can be represented using numerical coordinates such as:

```text
(x, y, z)
```

These structured features are then used for further processing.

---

#  Step 4 — Feature Extraction

Landmarks detected from individual frames form a sequence of numerical features.

```text
Frame 1 → Landmark Features
Frame 2 → Landmark Features
Frame 3 → Landmark Features
Frame 4 → Landmark Features
Frame 5 → Landmark Features
```

Together, they represent the movement of the sign over time.

```text
Landmark Features
        ↓
Temporal Sequence
        ↓
Recognition Model
```

---

#  Step 5 — Edge AI Processing

**Edge AI** means performing AI processing locally or close to where the data is generated.

Instead of sending continuous camera data to a cloud server:

```text
Camera
   ↓
Internet
   ↓
Cloud
   ↓
AI Processing
```

Edge AI can process information locally:

```text
Camera
   ↓
Local Device
   ↓
Edge AI
   ↓
AI Processing
```

### Benefits

- Lower latency
- Reduced cloud dependency
- Better operation with limited connectivity
- Reduced continuous data transmission
- Potentially improved privacy

---

#  Step 6 — LSTM-Based Sign Recognition

**LSTM = Long Short-Term Memory**

LSTM is a type of **Recurrent Neural Network (RNN)** designed for sequential data.

Sign language is temporal, meaning that the movement across multiple frames can be important.

```text
Frame 1 → Frame 2 → Frame 3 → Frame 4 → Frame 5
                         ↓
                       LSTM
                         ↓
                Temporal Pattern
                         ↓
                  Recognized Sign
```

The LSTM analyzes the sequence of landmark features and predicts the corresponding sign.

### Why LSTM?

A single frame may not contain enough information to recognize a dynamic sign.

The sequence of movements provides additional information.

> **MediaPipe extracts the landmarks, while LSTM learns the movement pattern across time.**

---

#  Step 7 — Sign Recognition

The recognition model predicts the corresponding sign from the landmark sequence.
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627

Example:

```text
<<<<<<< HEAD
Provider says:
"Please wait"

SAMVAAD:
Speech → Text → PLEASE → WAIT
=======
Landmark Sequence
        ↓
Recognition Model
        ↓
      HELLO
```

For multiple signs:

```text
Sign 1 → HELLO
Sign 2 → I
Sign 3 → NEED
Sign 4 → HELP
```

---

#  Step 8 — Sign to Text

The recognized signs are mapped to their corresponding words.

Example:

```text
Recognized Signs
        ↓
HELLO + I + NEED + HELP
        ↓
Text
        ↓
"Hello, I need help."
```

The resulting text represents the citizen's communication.

---

#  Step 9 — Text-to-Speech

**TTS = Text-to-Speech**

The generated text is converted into spoken audio.

```text
Text
 ↓
TTS
 ↓
Audio
 ↓
Speaker
```

The service provider can then hear the translated communication.

---

#  Citizen Mode — Complete Flow

```text
Citizen Signs in ISL
        ↓
     Camera
        ↓
   Video Frames
        ↓
    MediaPipe
        ↓
Landmark Extraction
        ↓
     Edge AI
        ↓
       LSTM
        ↓
  Sign Recognition
        ↓
      Text
        ↓
       TTS
        ↓
 Speech Output
        ↓
Service Provider
```

---

#  Provider Mode

## Speech / Text → ISL

Provider Mode allows a service provider to communicate back with the Deaf citizen.

### Complete Workflow

```text
Speech / Text
      ↓
     ASR
      ↓
     Text
      ↓
     NLP
      ↓
Domain & Intent Mapping
      ↓
   ISL Gloss
      ↓
Sign Repository
      ↓
Sign Representation
      ↓
ISL Output
```

---

#  Step 1 — Provider Input

The service provider can provide input using:

- 🎤 Speech
- ⌨️ Text

Example:

```text
"I want to book an appointment."
```

---

#  Step 2 — Automatic Speech Recognition

**ASR = Automatic Speech Recognition**

If the provider speaks, ASR converts the speech into text.

```text
Provider Speech
      ↓
     ASR
      ↓
     Text
```

If the provider directly enters text, ASR is not required.

---

#  Step 3 — Natural Language Processing

**NLP = Natural Language Processing**

NLP processes the text and helps the system understand its meaning and intent.

Example:

```text
"I want to book an appointment."

             ↓
            NLP
             ↓
      Meaning / Intent
```

NLP can help identify:

- Domain
- Intent
- Important information
- Context

---

#  Step 4 — Domain Mapping

SignBridge is designed around public-service domains such as:

- Healthcare
- Banking
- Government
- Education

Example:

```text
"I want to open a bank account."

             ↓
       Domain Mapping
             ↓
           Banking
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
```

Another example:

```text
<<<<<<< HEAD
Provider types:
"Hello"

SAMVAAD:
HELLO
=======
"I need to book a doctor's appointment."

             ↓
       Domain Mapping
             ↓
         Healthcare
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
```

---

<<<<<<< HEAD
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
=======
#  Step 5 — Intent Mapping

Intent mapping identifies what the provider wants to communicate.

Example:

```text
"I want to book an appointment."

             ↓
        Intent Mapping
             ↓
      Appointment Booking
```

Another example:

```text
"I need your identification document."

             ↓
        Intent Mapping
             ↓
              KYC
```

Domain and intent mapping enables service-specific communication.

---

#  Step 6 — ISL Gloss

After processing the language, the system can create an ISL-oriented intermediate representation.

This is referred to as **ISL Gloss**.

### Important

```text
ISL Gloss ≠ Dataset
```

ISL Gloss is a written or structured representation used to describe signs or sign sequences.

A dataset may contain:

```text
Sign Video
     +
Gloss Label
```

or:

```text
Sign Image
     +
Gloss Label
```

Therefore, ISL Gloss can act as an intermediate representation between language processing and the final sign representation.

---

#  Step 7 — Sign Repository

The ISL-oriented representation is mapped to the corresponding sign representation stored in a sign repository.

A sign repository can contain:

- Sign videos
- Sign images
- Sign labels
- Sign mappings
- Visual sign representations

Example:

```text
ISL Gloss
    ↓
   HELLO
    ↓
Sign Repository
    ↓
HELLO Sign Representation
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
```

---

<<<<<<< HEAD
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
=======
#  Step 8 — ISL Output

The final sign representation is presented to the Deaf citizen.

The provider's communication becomes:

```text
Speech / Text
      ↓
     ASR
      ↓
     NLP
      ↓
    Intent
      ↓
   ISL Gloss
      ↓
Sign Repository
      ↓
ISL Representation
      ↓
     Citizen
```

---

#  Bidirectional Communication

The major feature of SignBridge is two-way communication.

## Citizen → Provider

```text
ISL
 ↓
Camera
 ↓
MediaPipe
 ↓
Landmarks
 ↓
Edge AI
 ↓
LSTM
 ↓
Sign Recognition
 ↓
Text
 ↓
TTS
 ↓
Speech
```

## Provider → Citizen

```text
Speech / Text
 ↓
ASR
 ↓
NLP
 ↓
Domain & Intent
 ↓
ISL Gloss
 ↓
Sign Repository
 ↓
ISL Representation
```

Therefore:

```text
                 SIGNBRIDGE

            ISL ↔ Text ↔ Speech
```

---

#  System Architecture

SignBridge follows a **modular architecture**.

```text
                         SIGNBRIDGE
                             │
              ┌──────────────┴──────────────┐
              │                             │
        CITIZEN MODE                  PROVIDER MODE
              │                             │
              ↓                             ↓
         Camera Input                 Speech / Text
              │                             │
              ↓                             ↓
          MediaPipe                       ASR
              │                             │
              ↓                             ↓
          Landmarks                       NLP
              │                             │
              ↓                             ↓
           Edge AI                  Domain & Intent
              │                         Mapping
              ↓                             │
             LSTM                          ↓
              │                        ISL Gloss
              ↓                             │
             Text                           ↓
              │                     Sign Repository
              ↓                             │
             TTS                            ↓
              │                     Sign Representation
              ↓                             │
           Speech                           ↓
                                        ISL Output
```

---

#  Modular Architecture

Modular architecture means dividing the application into smaller functional components.

Possible SignBridge modules include:

```text
Camera Module
       ↓
ISL Recognition Module
       ↓
NLP Module
       ↓
Translation Module
       ↓
Speech Module
       ↓
Sign Representation Module
       ↓
Database Module
       ↓
API Module
```

Each module performs a specific function.

### Advantages

- Easier maintenance
- Easier testing
- Easier debugging
- Independent upgrades
- Better scalability
- Easier integration

For example, the LSTM recognition component can later be replaced by a more advanced model without redesigning the entire application.

---

#  Open APIs

**API = Application Programming Interface**

An API allows different software applications to communicate with each other.

SignBridge can expose its communication services through APIs.

Example:

```text
Government Hospital Application
              ↓
        SignBridge API
              ↓
    Communication Services
              ↓
            Result
              ↓
Government Hospital Application
```

This allows public-service systems to integrate SignBridge rather than building a separate ISL communication solution.

### Benefits

- Interoperability
- Reusability
- Scalability
- Standardization
- Government integration

---

#  Progressive Web Application

**PWA = Progressive Web Application**

A PWA allows users to access SignBridge through a web-based interface.

The objective is to reduce installation friction at public-service counters.

Users can potentially access SignBridge using:

- Smartphones
- Tablets
- Computers
- Devices with cameras

---

#  Edge AI

**Edge AI = Artificial Intelligence processed locally or close to the data source**

Edge AI allows suitable AI processing to happen locally instead of depending completely on a remote cloud service.

```text
Traditional Cloud Approach

Camera
  ↓
Internet
  ↓
Cloud
  ↓
AI Processing
```

```text
Edge AI Approach

Camera
  ↓
Local Device
  ↓
Edge AI
  ↓
Recognition
```

### Advantages

- Low latency
- Reduced cloud dependency
- Better operation with limited connectivity
- Reduced continuous data transmission
- Potentially improved privacy

---

#  Artificial Intelligence

**AI = Artificial Intelligence**

AI enables computer systems to perform tasks that normally require human intelligence.

SignBridge uses AI-related techniques for:

- Sign recognition
- Language processing
- Speech processing
- Translation

---

#  Machine Learning

**ML = Machine Learning**

Machine Learning allows models to learn patterns from data.

In SignBridge:

```text
Landmark Sequences
        ↓
Movement Patterns
        ↓
ISL Signs
```

---

#  Computer Vision

Computer Vision allows computers to process visual information.

In SignBridge, computer vision processes camera input and helps extract meaningful information from signing.

```text
Camera
   ↓
Video
   ↓
Computer Vision
   ↓
Landmarks
```

---

#  MediaPipe

MediaPipe is a real-time perception framework used for landmark detection.

It can detect:

- Hand landmarks
- Face landmarks
- Body/Pose landmarks

The extracted landmarks provide structured information for the recognition system.

---

#  LSTM

**LSTM = Long Short-Term Memory**

LSTM is a type of **Recurrent Neural Network (RNN)**.

It is designed to process sequential information.

```text
Frame 1
   ↓
Frame 2
   ↓
Frame 3
   ↓
Frame 4
   ↓
Frame 5
   ↓
LSTM
   ↓
Temporal Pattern
   ↓
Recognized Sign
```

LSTM is useful because sign language can depend on movement across time.

---

#  ASR

**ASR = Automatic Speech Recognition**

ASR converts:

```text
Speech → Text
```

It is primarily used in Provider Mode.

---

#  TTS

**TTS = Text-to-Speech**

TTS converts:

```text
Text → Speech
```

It is primarily used in Citizen Mode.

---

#  NLP

**NLP = Natural Language Processing**

NLP allows computers to process human language.

In SignBridge, NLP can help with:

- Text processing
- Intent identification
- Domain identification
- Context processing
- Preparing language for ISL representation

Example:

```text
"I want to open a bank account."

             ↓
            NLP

             ↓

Domain: Banking
Intent: Account Opening
```

---

#  Python

Python is used for backend development and AI/ML-related processing.

Python provides an ecosystem for:

- Machine Learning
- Computer Vision
- NLP
- Speech processing
- Web development

---

#  Django

Django is a Python-based web framework.

It can act as the central backend and application orchestration layer.

```text
Frontend
   ↓
Django Backend
   ↓
AI / Processing Modules
   ↓
Database
```

Django can handle:

- URL routing
- Backend logic
- API endpoints
- Database communication
- Application integration

---

#  Frontend Technologies

## HTML5

**HTML5 = HyperText Markup Language 5**

Used to structure the web interface.

## CSS3

**CSS3 = Cascading Style Sheets 3**

Used for styling, layout and visual presentation.

## JavaScript

Used for:

- User interaction
- Camera access
- Dynamic content
- Frontend functionality
- Communication with backend APIs

---

#  PostgreSQL

PostgreSQL is an open-source relational database management system.

It can be used to store structured application data such as:

- User information
- Language configuration
- Sign mappings
- Translation-related information
- Application metadata

The application can communicate with PostgreSQL through Django ORM.

---

#  SQL

**SQL = Structured Query Language**

SQL is used to interact with relational databases.

It supports operations such as:

- Create
- Read
- Update
- Delete

---

#  Django ORM

**ORM = Object-Relational Mapping**

Django ORM provides an abstraction between the Django application and PostgreSQL.

```text
Django Application
       ↓
   Django ORM
       ↓
   PostgreSQL
```

This allows database models to be managed through Python code.

---

#  REST API

**REST = Representational State Transfer**

A REST API provides a standardized way for applications to communicate over HTTP.

Example:

```text
Frontend
   ↓
REST API
   ↓
Django
   ↓
AI / Database
   ↓
Response
   ↓
Frontend
```

---

#  Complete Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML5 | Web structure |
| Frontend | CSS3 | Styling and layout |
| Frontend | JavaScript | User interaction |
| Application | PWA | Easy web access |
| Backend | Python | Backend and AI development |
| Backend | Django | Web framework |
| Computer Vision | MediaPipe | Landmark detection |
| AI | Edge AI | Local processing |
| Machine Learning | LSTM | Sequential sign recognition |
| NLP | NLP | Language and intent processing |
| Speech | ASR | Speech to text |
| Speech | TTS | Text to speech |
| Database | PostgreSQL | Persistent data storage |
| Database | SQL | Database operations |
| Integration | REST API | System communication |

---

#  Recommended Policy

SignBridge proposes four major policy recommendations.

## 1. Standardized Citizen Access

Deploy SignBridge through a standardized PWA with dual-mode access so citizens can access the platform without complicated installation requirements.

## 2. Privacy-Preserving Edge AI

Use MediaPipe and Edge AI for local ISL recognition to reduce latency, cloud dependency and unnecessary transmission of camera data.

## 3. Bidirectional Communication

Enable:

```text
ISL → Text / Speech
        ↕
Speech / Text → ISL
```

This enables two-way communication between citizens and service providers.

## 4. Open APIs & Government Integration

Provide standardized APIs so SignBridge can integrate with existing public-service systems.

This supports:

- Interoperability
- Scalability
- Reusability
- Standardization
- Government adoption

---

#  Current MVP

SignBridge is currently designed as an **MVP (Minimum Viable Product)**.

The MVP focuses on:

- Demonstrating the communication concept
- Validating the core workflow
- Testing user interaction
- Demonstrating the technology pipeline
- Maintaining practical computational requirements

The current prototype uses a computationally manageable approach.

A complete real-time 3D sign-language avatar is considered future scope because continuous 3D sign generation can require significant computational resources.

---

#  Future Scope

## 1. Larger ISL Vocabulary

Increase the number of signs supported by the recognition system.

## 2. Larger Training Datasets

Use larger and more diverse ISL datasets to improve:

- Recognition accuracy
- Robustness
- Generalization

## 3. Advanced AI Models

Explore advanced computer vision and sequence models as more training data and computational resources become available.

## 4. Real-Time 3D Sign Avatar

Develop a 3D avatar capable of generating continuous sign-language animations.

Potential challenges include:

- Real-time animation
- Computational requirements
- Skeletal movement
- Sign-language grammar
- Continuous sentence generation

## 5. Government Integration

Integrate SignBridge with:

- Healthcare systems
- Banking platforms
- Government service portals
- Educational systems
- Other public-service platforms

## 6. Open API Ecosystem

Allow authorized external applications to use SignBridge communication services through standardized APIs.

---

#  Scalability Roadmap

## Stage 1 — MVP Pilot

### 1–4 Months

Objectives:

- Validate ISL recognition
- Validate communication
- Test usability
- Test reliability
- Pilot the solution

Target sectors:

- Healthcare
- Government
- Banking
- Education

---

## Stage 2 — State Expansion

### 5–10 Months

Objectives:

- Expand ISL vocabulary
- Improve NLP
- Expand sign repository
- Integrate with state e-Governance systems
- Integrate with e-Hospital systems

---

## Stage 3 — National Scale

### 11–18 Months

Objectives:

- Deploy across multiple public-service sectors
- Standardize digital ISL resources
- Improve accessibility
- Support wider adoption

---

#  Scaling Mechanism

SignBridge uses:

```text
Modular Architecture
        +
     Open APIs
        ↓
Easy Integration
        ↓
State Expansion
        ↓
National Deployment
```

The modular architecture allows individual components to evolve independently.

Open APIs allow external public-service systems to integrate with the platform.

---

#  Key Innovations

## 1. Bidirectional ISL Communication

Supports:

```text
ISL → Text / Speech
```

and:

```text
Speech / Text → ISL
```

## 2. Edge AI Powered

Supports:

- Low latency
- Reduced cloud dependency
- Better operation with limited connectivity
- Reduced continuous data transmission

## 3. Domain-Aware Intelligence

Designed for service-specific vocabulary and intents in:

- Healthcare
- Banking
- Government
- Education

## 4. Accessible and Scalable

The modular and API-ready architecture allows integration with existing public-service systems without requiring major hardware changes.

---

#  Healthcare Use Case

SignBridge can support communication during:

- Registration
- Triage
- Routine communication

Example:

```text
Deaf Citizen
     ↓
    ISL
     ↓
SignBridge
     ↓
Text / Speech
     ↓
Healthcare Staff
```

The healthcare staff can respond through:

```text
Healthcare Staff
     ↓
Speech / Text
     ↓
SignBridge
     ↓
ISL
     ↓
Deaf Citizen
```

---

#  Banking Use Case

SignBridge can support routine communication involving:

- KYC
- Transactions
- Customer support
- Account-related interactions

---

#  Government Use Case

SignBridge can support communication at:

- Government offices
- Panchayat services
- Public-service counters

---

#  Education Use Case

SignBridge can support:

- Classrooms
- Learning
- Examinations
- Student-service interactions

---

#  Current Limitations

SignBridge is currently an MVP and has limitations.

## Limited ISL Vocabulary

The current implementation may support a limited set of signs compared with the full complexity of Indian Sign Language.

## Training Data

Larger and more diverse datasets are required for more robust recognition.

## Recognition Accuracy

Recognition performance can vary depending on:

- Lighting
- Camera quality
- Background
- Distance
- Signing speed
- Individual signing variation

## Continuous Translation

Continuous sign-language translation is more complex than recognizing isolated signs.

## 3D Sign Generation

Real-time 3D sign-language generation requires significant computational resources.

These limitations provide clear directions for future development.

---

#  Security & Privacy

For production deployment, SignBridge should consider:

- HTTPS
- Authentication
- Authorization
- Secure API endpoints
- Secure database configuration
- Environment variables for secrets
- Protection of user data
- Appropriate data retention policies
- Privacy-preserving processing

Never commit the following to the repository:

- Passwords
- API keys
- Secret keys
- Database credentials
- Private configuration

---

#  Requirements

Before running SignBridge, install:

- Python 3.x
- Git
- pip
- Virtual environment support

Project dependencies are listed in:

```text
requirements.txt
```

---

#  Installation

## Step 1 — Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

## Step 2 — Create a Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
```

Activate:

```bash
source venv/bin/activate
```

## Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

#  Environment Configuration

If environment variables are required, create a `.env` file.

Example:

```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=your-database-url
```

Do not commit `.env` to GitHub.

Use `.env.example` to document required variables without exposing actual credentials.

---

#  Database Setup

If PostgreSQL is configured, provide the database connection through the environment configuration.

Run Django migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

---

#  Running the Project

Start the Django development server:

```bash
python manage.py runserver
```

Open the application in your browser:
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627

```text
http://127.0.0.1:8000/
```

---

<<<<<<< HEAD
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
=======
#  Development Workflow

The general development workflow is:

```text
Clone Repository
       ↓
Create Virtual Environment
       ↓
Install Dependencies
       ↓
Configure Environment
       ↓
Configure Database
       ↓
Run Migrations
       ↓
Start Django Server
       ↓
Open Application
       ↓
Test Citizen Mode
       ↓
Test Provider Mode
       ↓
Test APIs
       ↓
Improve AI Models
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
```

---

<<<<<<< HEAD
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
=======
#  Project Structure

The exact structure may vary depending on the implementation.

A typical Django-based structure can look like:

```text
SignBridge/
│
├── manage.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
│
├── project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── app/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── ...
│
├── templates/
│
├── static/
│
├── media/
│
└── ...
```

---

#  Testing

SignBridge should be tested at different levels.

## Frontend Testing

Test:

- User interface
- Camera access
- Responsive design
- User interactions

## ISL Recognition Testing

Test:

- Landmark detection
- Sign recognition
- Different lighting conditions
- Different backgrounds
- Different signing speeds

## NLP Testing

Test:

- Text processing
- Intent detection
- Domain detection

## Speech Testing

Test:

- ASR accuracy
- TTS output

## Backend Testing

Test:

- API endpoints
- Database operations
- Error handling
- Request/response flow

---

#  Example End-to-End Interaction

Consider a Deaf citizen visiting a government office.

## Citizen Communication

```text
Citizen Signs
      ↓
Camera
      ↓
MediaPipe
      ↓
Landmarks
      ↓
Edge AI
      ↓
LSTM
      ↓
Sign Recognition
      ↓
Text
      ↓
TTS
      ↓
Officer hears the message
```

## Officer Response

```text
Officer Speaks / Types
      ↓
ASR / Text Input
      ↓
NLP
      ↓
Domain
      ↓
Intent
      ↓
ISL Gloss
      ↓
Sign Repository
      ↓
ISL Representation
      ↓
Citizen sees the response
```

---

#  Project Goal

The long-term goal of SignBridge is:

> **To make public-service counters more accessible to Deaf citizens by enabling independent two-way communication using Indian Sign Language, text and speech.**

---

#  Project Vision

The vision of SignBridge is to make accessibility a built-in part of public-service communication.

```text
                 SIGNBRIDGE

             Deaf Citizen
                  ↕
                 ISL
                  ↕
                Text
                  ↕
               Speech
                  ↕
          Service Provider
```

---

#  Team

## Project SignBridge

**Global Academy of Technology, Bengaluru**

**Young Indians (Yi) Bengaluru — Accessibility Track**

### Team Members

- Kishor T L
- Meghana
- Parvati H
- Lohith H
- Namith K

---

# 📄 License

Copyright © 2026 SignBridge Team

SignBridge is licensed under the **Apache License 2.0**.

You may use, modify, distribute, and build upon this project in accordance with the terms of the Apache License 2.0.

The complete license text is available in the `LICENSE` file included in this repository.

Official license:

https://www.apache.org/licenses/LICENSE-2.0

---

#  Apache License 2.0

The Apache License 2.0 permits:

- Commercial use
- Private use
- Modification
- Distribution
- Patent use

subject to the conditions specified in the license.

Users and contributors should refer to the `LICENSE` file for the complete terms and conditions.

---

#  Acknowledgement

SignBridge is developed with the objective of improving accessibility for Deaf citizens and supporting more inclusive public services.

The project is intended as a technology framework that can be further developed, evaluated and integrated into real-world public-service environments.

---

#  SignBridge

> **Bridging Communication. Enabling Accessibility.**

```text
        ISL
         ↕
       TEXT
         ↕
      SPEECH

    SIGNBRIDGE
```

**ISL ↔ Text ↔ Speech**

SignBridge aims to transform accessibility from an additional feature into an integral part of public-service communication.
>>>>>>> bdd53f953955263f0fb86d0dedf9b5b6568ee627
