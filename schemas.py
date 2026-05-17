# schemas.py

# ─── DIAGNOSIS SERIALIZERS ───────────────────────────────

def diagnosis_serializer(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        "patient_id": doc["patient_id"],
        "symptoms": doc["symptoms"],
        "diagnosis": doc["diagnosis"],
        "severity": doc["severity"],
        "notes": doc.get("notes"),
        "prescribed_medication": doc.get("prescribed_medication"),
        "follow_up_date": doc.get("follow_up_date"),
        "diagnosed_at": doc["diagnosed_at"],
    }

def diagnosis_list_serializer(docs) -> list:
    return [diagnosis_serializer(doc) for doc in docs]


# ─── PATIENT SERIALIZERS ─────────────────────────────────

def patient_serializer(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        "full_name": doc["full_name"],
        "age": doc["age"],
        "gender": doc["gender"],
        "phone": doc.get("phone"),
        "email": doc.get("email"),
        "address": doc.get("address"),
        "blood_group": doc.get("blood_group"),
        "genotype": doc.get("genotype"),
        "allergies": doc.get("allergies"),
        "existing_conditions": doc.get("existing_conditions"),
        "registered_at": doc["registered_at"],
    }

def patient_list_serializer(docs) -> list:
    return [patient_serializer(doc) for doc in docs]