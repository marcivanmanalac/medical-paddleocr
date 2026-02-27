import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

from models import Role, UserInDB
from database import db

async def init_db():
    print("Connecting to MongoDB...")
    # Using imported db from database.py
    
    # Check if users already exist
    count = await db.users.count_documents({})
    if count > 0:
        print("Database already initialized with users.")
        return
        
    print("Creating default users...")
    password_hash = get_password_hash("TestPassword123")
    
    users = [
        UserInDB(
            username="TestAdmin",
            full_name="System Administrator",
            role=Role.ADMIN,
            hashed_password=password_hash
        ),
        UserInDB(
            username="TestDoctor",
            full_name="Dr. Smith",
            role=Role.DOCTOR,
            hashed_password=password_hash
        ),
        UserInDB(
            username="TestPatient",
            full_name="John Doe",
            role=Role.PATIENT,
            hashed_password=password_hash
        )
    ]
    
    # Insert users
    for user in users:
        await db.users.insert_one(user.model_dump())
        print(f"Created user: {user.username} with role {user.role}")
        
    print("Database initialization complete.")

if __name__ == "__main__":
    asyncio.run(init_db())
