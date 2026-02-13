from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import os

class Database:
    def __init__(self):
        mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        self.client = AsyncIOMotorClient(mongo_url)
        self.db = self.client.metro_ticketing
        self.tickets = self.db.tickets
    
    async def insert_ticket(self, ticket_data):
        """Insert a new ticket"""
        result = await self.tickets.insert_one(ticket_data)
        return result.inserted_id
    
    async def get_ticket(self, ticket_id: str):
        """Get ticket by ID"""
        ticket = await self.tickets.find_one({"ticket_id": ticket_id})
        if ticket:
            ticket.pop("_id", None)
        return ticket
    
    async def get_active_tickets(self):
        """Get all active tickets (not yet entered)"""
        cursor = self.tickets.find({
            "journey_status": "Active",
            "entry_verified": {"$ne": True}
        })
        tickets = await cursor.to_list(length=None)
        return tickets
    
    async def get_entered_tickets(self):
        """Get all tickets where entry has been verified"""
        cursor = self.tickets.find({
            "journey_status": "Active",
            "entry_verified": True
        })
        tickets = await cursor.to_list(length=None)
        return tickets
    
    async def mark_entry_verified(self, ticket_id: str):
        """Mark that passenger has entered the station"""
        result = await self.tickets.update_one(
            {"ticket_id": ticket_id},
            {
                "$set": {
                    "entry_verified": True,
                    "entry_time": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0
    
    async def complete_journey(self, ticket_id: str):
        """Mark journey as completed and delete biometric data immediately"""
        result = await self.tickets.update_one(
            {"ticket_id": ticket_id},
            {
                "$set": {
                    "journey_status": "Completed",
                    "completed_at": datetime.utcnow()
                },
                "$unset": {
                    "encrypted_face_encoding": "",  # Delete immediately
                    "entry_verified": ""
                }
            }
        )
        return result.modified_count > 0
