import os
from motor.motor_asyncio import AsyncIOMotorClient

# MongoDB setup
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URI)
db = client.medical_ocr
