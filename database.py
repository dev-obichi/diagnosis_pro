from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

client = AsyncIOMotorClient(os.getenv("MONGO_URI"))
db = client.diagnosisDB

diagnosis_collection = db.get_collection("diagnoses")
doctors_collection = db.get_collection("doctors")
patients_collection = db.get_collection("patients")