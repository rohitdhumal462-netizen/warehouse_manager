# Portfolio Builder - Flask & Firebase Backend

This repository contains the backend for the AI-powered Portfolio Builder application. It is built as a modular Python Flask application deployed on Firebase Cloud Functions, connected to Firestore and integrated with Google Gemini API for content suggestions.

## Repository Structure

```text
├── README.md
├── .gitignore
├── firebase.json
├── .firebaserc
├── firestore.rules
├── firestore.indexes.json
│
└── functions/
    ├── main.py              # Flask/Firebase API routes entry point
    ├── requirements.txt     # Python dependencies
    ├── .gitignore
    │
    ├── routes/              # Modular API blueprints
    │   ├── auth.py
    │   ├── portfolio.py
    │   └── ai.py
    │
    ├── services/            # Database and External SDK clients
    │   ├── firebase_service.py
    │   └── ai_service.py
    │
    ├── utils/               # Decorators & validators
    │   ├── validators.py
    │   └── auth_helpers.py
    │
    ├── models/              # Data model documentation
    │   ├── user.py
    │   ├── project.py
    │   └── experience.py
    │
    └── tests/               # Backend testing templates
        ├── test_auth.py
        └── test_portfolio.py
```

## Features
- **Firebase Authentication Validation**: Decodes and verifies incoming Firebase JWT tokens, supporting local sandbox testing mode.
- **Portfolio Management**: Complete RESTful CRUD for candidate metadata, experiences, projects, and external links.
- **AI Content suggestions**: Dynamic bio and description generation powered by Google Gemini API (`google-genai`).

## Setup & Local Development

1. **Prerequisites**: Python 3.10+, Google Cloud Default Credentials / Service Account.
2. **Environment Variables**: Make sure to set `GEMINI_API_KEY` for AI features and any Firebase environment variables.
3. **Local Dry Run**:
   ```bash
   cd functions
   python -m venv venv
   # Activate venv
   pip install -r requirements.txt
   ```
   Website link:https://product-orders-dashboard-244422993959.asia-southeast1.run.app
