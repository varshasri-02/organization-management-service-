from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure

try:
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    # Test connection
    client.admin.command('ping')
    print("Connected to MongoDB")
except ConnectionFailure:
    print("Failed to connect to MongoDB")

master_db = client.master

def get_org_db(org_name: str):
    return client[org_name]