"""Script to clear all tickets from the database"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

async def clear_tickets():
    mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client.metro_ticketing
    tickets = db.tickets
    
    result = await tickets.delete_many({})
    print(f"Deleted {result.deleted_count} tickets from database")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(clear_tickets())
