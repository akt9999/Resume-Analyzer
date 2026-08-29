import jwt
import time
import os

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def create_token():
    now = time.time()
    payload = {
        "sub": "Thotakura",
        "iat": int(now),
        "exp": (int(now) + 24 * 60 * 60)
    }


    token = jwt.encode(payload, SECRET_KEY, ALGORITHM)
    return token

def verify_token(token):
    try:
        if token is None:
            return {"message": "No Token"}
        token_check = jwt.decode(token, SECRET_KEY, ALGORITHM)
        return token_check

    except jwt.ExpiredSignatureError:
        return {"message": "Token expired"}

    except jwt.InvalidTokenError:
        return {"message": "Invalid token"}