import firebase_admin
from firebase_admin import firestore

# Ensure Firebase Admin SDK is initialized
if not firebase_admin._apps:
    firebase_admin.initialize_app()

db = None

def get_db():
    global db
    if db is None:
        db = firestore.client()
    return db
