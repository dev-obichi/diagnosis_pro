from fastapi import APIRouter, HTTPException
from bson import ObjectId
from database import diagnosis_collection
from models import DiagnosisCreate, DiagnosisUpdate
from schemas import diagnosis_serializer, diagnosis_list_serializer

router = APIRouter(prefix="/diagnoses", tags=["Diagnoses"])


# CREATE
@router.post("/", status_code=201)
async def create_diagnosis(data: DiagnosisCreate):
    result = await diagnosis_collection.insert_one(data.model_dump())
    new_doc = await diagnosis_collection.find_one({"_id": result.inserted_id})
    return diagnosis_serializer(new_doc)


# GET ALL
@router.get("/")
async def get_all_diagnoses():
    docs = await diagnosis_collection.find().to_list(100)
    return diagnosis_list_serializer(docs)


# GET ONE
@router.get("/{id}")
async def get_diagnosis(id: str):
    doc = await diagnosis_collection.find_one({"_id": ObjectId(id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Diagnosis not found")
    return diagnosis_serializer(doc)


# SEARCH BY PATIENT NAME
@router.get("/search/{name}")
async def search_by_patient(name: str):
    docs = await diagnosis_collection.find(
        {"patient_name": {"$regex": name, "$options": "i"}}
    ).to_list(50)
    return diagnosis_list_serializer(docs)


# UPDATE
@router.put("/{id}")
async def update_diagnosis(id: str, data: DiagnosisUpdate):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    result = await diagnosis_collection.update_one(
        {"_id": ObjectId(id)}, {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Diagnosis not found")
    updated = await diagnosis_collection.find_one({"_id": ObjectId(id)})
    return diagnosis_serializer(updated)


# DELETE
@router.delete("/{id}")
async def delete_diagnosis(id: str):
    result = await diagnosis_collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Diagnosis not found")
    return {"message": "Diagnosis deleted successfully"}