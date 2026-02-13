from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from services.ticket_service import TicketService
from models.ticket import TicketCreate, TicketResponse

router = APIRouter()
ticket_service = TicketService()

@router.post("/create-ticket", response_model=TicketResponse)
async def create_ticket(
    passenger_id: str = Form(...),
    source_station: str = Form(...),
    destination_station: str = Form(...),
    fare: float = Form(...),
    face_image: UploadFile = File(...)
):
    """Create a new metro ticket with facial recognition"""
    try:
        image_data = await face_image.read()
        ticket = await ticket_service.create_ticket(
            passenger_id, source_station, destination_station, fare, image_data
        )
        return ticket
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating ticket: {str(e)}")

@router.get("/ticket/{ticket_id}")
async def get_ticket(ticket_id: str):
    """Get ticket details by ID"""
    ticket = await ticket_service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
