# routes/patients.py
from fastapi import APIRouter, HTTPException
from bson import ObjectId
from bson.errors import InvalidId
from database import patients_collection, diagnosis_collection
from models import PatientCreate, PatientUpdate
from schemas import patient_serializer, patient_list_serializer, diagnosis_list_serializer

router = APIRouter(prefix="/patients", tags=["Patients"])


# ─── HELPERS ─────────────────────────────────────────────

def validate_object_id(id: str):
    try:
        return ObjectId(id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid patient ID format")


# ─── CREATE PATIENT ──────────────────────────────────────

@router.post("/", status_code=201)
async def create_patient(data: PatientCreate):
    # check if patient with same name + phone already exists
    existing = await patients_collection.find_one({
        "full_name": data.full_name,
        "phone": data.phone
    })
    if existing:
        raise HTTPException(status_code=409, detail="Patient already exists")

    result = await patients_collection.insert_one(data.model_dump())
    new_doc = await patients_collection.find_one({"_id": result.inserted_id})
    return patient_serializer(new_doc)


# ─── GET ALL PATIENTS ────────────────────────────────────

@router.get("/")
async def get_all_patients(page: int = 1, limit: int = 10):
    skip = (page - 1) * limit
    docs = await patients_collection.find().skip(skip).limit(limit).to_list(limit)
    total = await patients_collection.count_documents({})
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "patients": patient_list_serializer(docs)
    }


# ─── GET ONE PATIENT ─────────────────────────────────────

@router.get("/{id}")
async def get_patient(id: str):
    oid = validate_object_id(id)
    doc = await patients_collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient_serializer(doc)


# ─── SEARCH BY NAME ──────────────────────────────────────

@router.get("/search/{name}")
async def search_patient(name: str):
    docs = await patients_collection.find(
        {"full_name": {"$regex": name, "$options": "i"}}
    ).to_list(50)
    if not docs:
        raise HTTPException(status_code=404, detail="No patients found")
    return patient_list_serializer(docs)


# ─── GET PATIENT DIAGNOSIS HISTORY ───────────────────────

@router.get("/{id}/history")
async def get_patient_history(id: str):
    validate_object_id(id)
    patient = await patients_collection.find_one({"_id": ObjectId(id)})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    diagnoses = await diagnosis_collection.find(
        {"patient_id": id}
    ).sort("diagnosed_at", -1).to_list(100)

    return {
        "patient": patient_serializer(patient),
        "total_visits": len(diagnoses),
        "diagnoses": diagnosis_list_serializer(diagnoses)
    }


# ─── UPDATE PATIENT ──────────────────────────────────────

@router.put("/{id}")
async def update_patient(id: str, data: PatientUpdate):
    oid = validate_object_id(id)
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    result = await patients_collection.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Patient not found")

    updated = await patients_collection.find_one({"_id": oid})
    return patient_serializer(updated)


# ─── DELETE PATIENT ──────────────────────────────────────

@router.delete("/{id}")
async def delete_patient(id: str):
    oid = validate_object_id(id)
    result = await patients_collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Patient not found")

    # also remove all their diagnoses
    await diagnosis_collection.delete_many({"patient_id": id})

    return {"message": "Patient and related diagnoses deleted successfully"}