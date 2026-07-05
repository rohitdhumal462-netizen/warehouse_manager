class User:
    """
    User Data Model Definition
    
    Firestore Collection: 'users'
    Document ID: uid (or sandboxed username-uid)
    
    Fields:
        uid (str): Unique user identifier.
        email (str): Registered user email.
        password (str): Hashed password (or plain text in sandbox).
        displayName (str): Full name of the candidate.
        username (str): Unique username handle for public portfolio display.
        bio (str): Custom bio text.
        photoURL (str): User profile image link.
    """
    def __init__(self, uid, email, password, display_name, username, bio="", photo_url=""):
        self.uid = uid
        self.email = email
        self.password = password
        self.display_name = display_name
        self.username = username
        self.bio = bio
        self.photo_url = photo_url

    def to_dict(self):
        return {
            "uid": self.uid,
            "email": self.email,
            "password": self.password,
            "displayName": self.display_name,
            "username": self.username,
            "bio": self.bio,
            "photoURL": self.photo_url
        }
