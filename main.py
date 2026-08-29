from fastapi import FastAPI, Depends, Request
from config import templates
from auth import router as auth_router
from dotenv import load_dotenv
from exceptions.custom import DirectToLogin, RootTokenMissing
from exceptions.handler import direct_to_login, root_token_missing, page_not_exist
from dependencies import get_user
from upload import router as upload_router
from documents import router as document_router
from starlette.exceptions import HTTPException as StarletteHTTPException


app = FastAPI()
app.include_router(auth_router)
app.include_router(upload_router)
app.include_router(document_router)

app.add_exception_handler(DirectToLogin, direct_to_login)
app.add_exception_handler(RootTokenMissing, root_token_missing)
app.add_exception_handler(StarletteHTTPException, page_not_exist)

@app.get("/")
def root(request: Request, user = Depends(get_user)):
    return templates.TemplateResponse(request, "home.html", {"token": user})