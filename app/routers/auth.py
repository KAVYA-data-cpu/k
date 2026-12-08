from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication & Farmer Profile"])


class RegisterRequest(BaseModel):
    full_name: str
    password: str
    email: Optional[str] = None
    phone: Optional[str] = None
    farm_city: Optional[str] = ""
    farm_state: Optional[str] = ""
    soil_type: Optional[str] = ""
    farm_size_acres: Optional[float] = None
    preferred_crop: Optional[str] = ""
    preferred_lang: Optional[str] = "en"


class LoginRequest(BaseModel):
    identifier: str
    password: str


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    farm_city: Optional[str] = None
    farm_state: Optional[str] = None
    soil_type: Optional[str] = None
    farm_size_acres: Optional[float] = None
    preferred_crop: Optional[str] = None
    preferred_lang: Optional[str] = None


@router.post("/register")
def register(req: RegisterRequest):
    try:
        user, token = auth_service.register_user(
            full_name=req.full_name,
            password=req.password,
            email=req.email,
            phone=req.phone,
            farm_city=req.farm_city or "",
            farm_state=req.farm_state or "",
            soil_type=req.soil_type or "",
            farm_size_acres=req.farm_size_acres,
            preferred_crop=req.preferred_crop or "",
            preferred_lang=req.preferred_lang or "en",
        )
        return {"token": token, "user": user, "message": "Farmer account created successfully."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login")
def login(req: LoginRequest):
    try:
        user, token = auth_service.authenticate_user(req.identifier, req.password)
        return {"token": token, "user": user, "message": "Logged in successfully."}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/me")
def me(user: dict = Depends(auth_service.get_required_user)):
    summary = auth_service.get_user_summary(user["id"])
    return {"user": user, **summary}


@router.put("/profile")
def update_profile(req: ProfileUpdateRequest, user: dict = Depends(auth_service.get_required_user)):
    updates = {k: v for k, v in req.model_dump().items() if v is not None}
    updated = auth_service.update_user_profile(user["id"], updates)
    return {"user": updated, "message": "Farmer profile updated."}


@router.post("/logout")
def logout():
    return {"ok": True}
