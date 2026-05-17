# models.py
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Literal
from datetime import datetime


# ─── DOCTOR MODELS ───────────────────────────────────────

class DoctorCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6)
    specialty: str
    role: Literal["doctor", "viewer"] = "doctor"

class DoctorLogin(BaseModel):
    email: EmailStr
    password: str

class DoctorResponse(BaseModel):
    id: str
    full_name: str
    email: str
    specialty: str
    role: str
    created_at: datetime


# ─── PATIENT MODELS ──────────────────────────────────────

class PatientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    age: int = Field(gt=0, lt=150)
    gender: Literal["male", "female", "other"]
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    blood_group: Optional[Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]] = None
    genotype: Optional[Literal["AA", "AS", "SS", "AC", "SC"]] = None
    allergies: Optional[list[str]] = None       # e.g. ["penicillin", "latex"]
    existing_conditions: Optional[list[str]] = None  # e.g. ["diabetes", "hypertension"]
    registered_at: datetime = Field(default_factory=datetime.utcnow)

class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    blood_group: Optional[str] = None
    genotype: Optional[str] = None
    allergies: Optional[list[str]] = None
    existing_conditions: Optional[list[str]] = None

class PatientResponse(PatientCreate):
    id: str


# ─── DIAGNOSIS MODELS ────────────────────────────────────

class DiagnosisCreate(BaseModel):
    patient_id: str                              # ← links to a Patient document
    symptoms: list[str] = Field(min_length=1)
    diagnosis: str = Field(min_length=2)
    severity: Literal["mild", "moderate", "severe"]
    notes: Optional[str] = None
    prescribed_medication: Optional[list[str]] = None  # e.g. ["Paracetamol 500mg"]
    follow_up_date: Optional[datetime] = None
    diagnosed_at: datetime = Field(default_factory=datetime.utcnow)

class DiagnosisUpdate(BaseModel):
    symptoms: Optional[list[str]] = None
    diagnosis: Optional[str] = None
    severity: Optional[str] = None
    notes: Optional[str] = None
    prescribed_medication: Optional[list[str]] = None
    follow_up_date: Optional[datetime] = None

class DiagnosisResponse(DiagnosisCreate):
    id: str