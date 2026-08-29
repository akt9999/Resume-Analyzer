from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from dependencies import get_user
from config import templates
import os 
import jwttoken
router = APIRouter(prefix = "/auth", tags = ["auth"]);

@router.get("/login")
def login_page(user = Depends(get_user)):
    return RedirectResponse(url = "/", status_code=303)

@router.post("/login-backend")
def login(request: Request, email:str = Form(...), password:str = Form(...)):
    if(email == os.getenv("USER_EMAIL") and password == os.getenv("USER_PASSWORD")):
        response = RedirectResponse(url = "/", status_code= 303)
        token = jwttoken.create_token()

        response.set_cookie(key="access_token", value = token, secure=False, samesite="lax", httponly=True, max_age=3600 * 24)

        return response

    else:
        return templates.TemplateResponse(request, "login.html", {"error": "Invalid credentials"})

@router.get("/logout")
def logout():
    response = RedirectResponse(url = "/", status_code= 303)
    response.delete_cookie(key = "access_token", httponly=True, samesite="lax", secure = False )
    return response
