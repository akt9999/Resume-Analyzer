from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from dependencies import get_user

router = APIRouter()

@router.get("/upload")
def upload(user = Depends(get_user)):
    return RedirectResponse(url = "/documents", status_code= 303)