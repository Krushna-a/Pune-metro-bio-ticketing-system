from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TicketCreate(BaseModel):
    passenger_id: str
    source_station: str
    destination_station: str
    fare: float

class TicketResponse(BaseModel):
    ticket_id: str
    passenger_id: str
    source_station: str
    destination_station: str
    fare: float
    journey_status: str
    created_at: datetime
    message: str

class VerificationResult(BaseModel):
    success: bool
    message: str
    ticket_id: Optional[str] = None
    passenger_id: Optional[str] = None
