from fastapi import FastAPI
from routes.diagnosis import router as diagnosis_router
from routes.doctor import router as doctor_router
from routes.patient import router as patient_router
from database import diagnosis_collection, doctors_collection, patients_collection
from models import DoctorCreate, DoctorLogin, DoctorResponse, PatientCreate, PatientUpdate, PatientResponse, DiagnosisCreate
from schemas import diagnosis_serializer, diagnosis_list_serializer, patient_serializer, patient_list

app = FastAPI(
    title="Diagnosis Tracker API",
    description="Track basic patient diagnoses",
    version="1.0.0"
)

app.include_router(diagnosis_router)
app.include_router(doctor_router)
app.include_router(patient_router)

@app.get("/")
async def root():
    return {"message": "Diagnosis Tracker API is running"}