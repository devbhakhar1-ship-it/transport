import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from dotenv import load_dotenv
import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_admin():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    # Check if admin already exists
    existing_admin = await db.users.find_one({"mobile": "9999999999"})
    
    if not existing_admin:
        hashed_password = pwd_context.hash("admin123")
        admin_user = {
            "mobile": "9999999999",
            "name": "Admin User",
            "role": "admin",
            "password": hashed_password
        }
        await db.users.insert_one(admin_user)
        print("✅ Admin user created successfully!")
        print("Mobile: 9999999999")
        print("Password: admin123")
    else:
        print("⚠️  Admin user already exists")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_admin())
