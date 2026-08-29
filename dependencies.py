from fastapi import Request
from jwttoken import verify_token
from exceptions.custom import DirectToLogin, RootTokenMissing

EXCEPTION_MAP = {
    "/auth/login": DirectToLogin,
    "/": RootTokenMissing,
    "/upload": DirectToLogin,
    "/documents": DirectToLogin
}

def get_user(request: Request):
    token = request.cookies.get("access_token")
    token_check = verify_token(token)

    if "message" in token_check:
        path = request.url.path

        if path in EXCEPTION_MAP:
            exception = EXCEPTION_MAP[path]
            raise exception()

    return token_check
