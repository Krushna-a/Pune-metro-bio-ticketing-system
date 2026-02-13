from datetime import datetime
from utils.face_recognition_util import FaceRecognitionUtil
from utils.encryption_util import EncryptionUtil
from utils.database import Database
import uuid

class TicketService:
    def __init__(self):
        self.face_util = FaceRecognitionUtil()
        self.encryption_util = EncryptionUtil()
        self.db = Database()
    
    async def create_ticket(self, passenger_id: str, source_station: str, 
                          destination_station: str, fare: float, image_data: bytes):
        """Create a new ticket with encrypted face encoding"""
        
        # Generate face encoding
        face_encoding = self.face_util.generate_encoding(image_data)
        if face_encoding is None:
            raise ValueError("No face detected in image or multiple faces found")
        
        # Encrypt face encoding
        encrypted_encoding = self.encryption_util.encrypt(face_encoding)
        
        # Create ticket record
        ticket_id = str(uuid.uuid4())
        ticket_data = {
            "ticket_id": ticket_id,
            "passenger_id": passenger_id,
            "source_station": source_station,
            "destination_station": destination_station,
            "fare": fare,
            "encrypted_face_encoding": encrypted_encoding,
            "journey_status": "Active",
            "created_at": datetime.utcnow()
        }
        
        # Save to database
        await self.db.insert_ticket(ticket_data)
        
        return {
            "ticket_id": ticket_id,
            "passenger_id": passenger_id,
            "source_station": source_station,
            "destination_station": destination_station,
            "fare": fare,
            "journey_status": "Active",
            "created_at": ticket_data["created_at"],
            "message": "Ticket created successfully"
        }
    
    async def get_ticket(self, ticket_id: str):
        """Get ticket by ID (without biometric data)"""
        ticket = await self.db.get_ticket(ticket_id)
        if ticket:
            # Remove sensitive data before returning
            ticket.pop("encrypted_face_encoding", None)
        return ticket
