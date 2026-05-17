# routes/doctors.py
from fastapi import APIRouter, HTTPException, Depends
from bson import ObjectId
from bson.errors import InvalidId
from database import doctors_collection
from models import DoctorCreate, DoctorUpdate, DoctorLogin
from schemas import doctor_serializer, doctor_list_serializer
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_doctor,
    require_role
)
from datetime import datetime

router = APIRouter(prefix="/doctors", tags=["Doctors"])


# ─── HELPERS ─────────────────────────────────────────────

def validate_object_id(id: str):
    try:
        return ObjectId(id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid ID format")


# ─── REGISTER ────────────────────────────────────────────

@router.post("/register", status_code=201)
async def register_doctor(data: DoctorCreate):
    existing = await doctors_collection.find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    doctor_dict = data.model_dump()
    doctor_dict["password"] = hash_password(doctor_dict["password"])
    doctor_dict["created_at"] = datetime.utcnow()

    result = await doctors_collection.insert_one(doctor_dict)
    new_doc = await doctors_collection.find_one({"_id": result.inserted_id})
    return doctor_serializer(new_doc)


# ─── LOGIN ───────────────────────────────────────────────

@router.post("/login")
async def login_doctor(data: DoctorLogin):
    doctor = await doctors_collection.find_one({"email": data.email})
    if not doctor or not verify_password(data.password, doctor["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(doctor["_id"]), "role": doctor["role"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "doctor": doctor_serializer(doctor)
    }


# ─── GET MY PROFILE ──────────────────────────────────────

@router.get("/me")
async def get_my_profile(current_doctor: dict = Depends(get_current_doctor)):
    return doctor_serializer(current_doctor)


# ─── GET ALL DOCTORS (admin/doctor only) ─────────────────

@router.get("/")
async def get_all_doctors(current_doctor: dict = Depends(get_current_doctor)):
    docs = await doctors_collection.find().to_list(100)
    return doctor_list_serializer(docs)


# ─── GET ONE DOCTOR ──────────────────────────────────────

@router.get("/{id}")
async def get_doctor(id: str, current_doctor: dict = Depends(get_current_doctor)):
    oid = validate_object_id(id)
    doc = await doctors_collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor_serializer(doc)


# ─── UPDATE DOCTOR ───────────────────────────────────────

@router.put("/{id}")
async def update_doctor(
    id: str,
    data: DoctorUpdate,
    current_doctor: dict = Depends(get_current_doctor)
):
    # doctors can only update their own profile
    if str(current_doctor["_id"]) != id:
        raise HTTPException(status_code=403, detail="You can only update your own profile")

    oid = validate_object_id(id)
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    await doctors_collection.update_one({"_id": oid}, {"$set": update_data})
    updated = await doctors_collection.find_one({"_id": oid})
    return doctor_serializer(updated)


# ─── DELETE DOCTOR (doctor role only) ───────────────────

@router.delete("/{id}")
async def delete_doctor(
    id: str,
    current_doctor: dict = Depends(require_role("doctor"))
):
    oid = validate_object_id(id)
    result = await doctors_collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return {"message": "Doctor deleted successfully"}