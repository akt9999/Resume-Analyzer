from exceptions.custom import DirectToLogin, RootTokenMissing
from fastapi import Request
from config import templates
from starlette.exceptions import HTTPException as StarletteHTTPException

def direct_to_login(request: Request, exc: DirectToLogin):
    return templates.TemplateResponse(request, "login.html")

def root_token_missing(request: Request, exc: RootTokenMissing):
    return templates.TemplateResponse(request, "home.html")

def page_not_exist(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 or exc.status_code == 405:
        return templates.TemplateResponse(request, "404.html")