from utils.face_recognition_util import FaceRecognitionUtil
from utils.encryption_util import EncryptionUtil
from utils.database import Database

class VerificationService:
    def __init__(self):
        self.face_util = FaceRecognitionUtil()
        self.encryption_util = EncryptionUtil()
        self.db = Database()
    
    async def verify_entry(self, image_data: bytes):
        """Verify passenger at entry gate"""
        
        # Generate face encoding from captured image
        captured_encoding = self.face_util.generate_encoding(image_data)
        if captured_encoding is None:
            raise ValueError("No face detected or multiple faces found")
        
        # Get all active tickets (not yet entered)
        active_tickets = await self.db.get_active_tickets()
        
        # Compare with each active ticket
        for ticket in active_tickets:
            encrypted_encoding = ticket["encrypted_face_encoding"]
            stored_encoding = self.encryption_util.decrypt(encrypted_encoding)
            
            if self.face_util.compare_faces(stored_encoding, captured_encoding):
                # Mark entry as verified
                await self.db.mark_entry_verified(ticket["ticket_id"])
                
                return {
                    "success": True,
                    "message": "Entry allowed and verified",
                    "ticket_id": ticket["ticket_id"],
                    "passenger_id": ticket["passenger_id"]
                }
        
        return {
            "success": False,
            "message": "No matching ticket found. Entry denied."
        }
    
    async def verify_exit(self, image_data: bytes):
        """Verify passenger at exit gate and complete journey"""
        
        # Generate face encoding from captured image
        captured_encoding = self.face_util.generate_encoding(image_data)
        if captured_encoding is None:
            raise ValueError("No face detected or multiple faces found")
        
        # Get all tickets that have entered (not just active)
        entered_tickets = await self.db.get_entered_tickets()
        
        # Compare with each entered ticket
        for ticket in entered_tickets:
            encrypted_encoding = ticket["encrypted_face_encoding"]
            stored_encoding = self.encryption_util.decrypt(encrypted_encoding)
            
            if self.face_util.compare_faces(stored_encoding, captured_encoding):
                # Check if user has actually entered
                if not ticket.get("entry_verified", False):
                    return {
                        "success": False,
                        "message": "Cannot exit without entering the station first. Please verify at entry gate.",
                        "ticket_id": ticket["ticket_id"]
                    }
                
                # Mark journey as completed and delete biometric data immediately
                await self.db.complete_journey(ticket["ticket_id"])
                
                return {
                    "success": True,
                    "message": "Journey completed. Biometric data deleted immediately.",
                    "ticket_id": ticket["ticket_id"],
                    "passenger_id": ticket["passenger_id"]
                }
        
        return {
            "success": False,
            "message": "No matching ticket found. Exit denied."
        }
