from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from routes import ticket_routes, verification_routes
import uvicorn

app = FastAPI(title="Smart Metro Ticketing System")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(ticket_routes.router, prefix="/api", tags=["Tickets"])
app.include_router(verification_routes.router, prefix="/api", tags=["Verification"])

@app.get("/")
def root():
    return {"message": "Smart Metro Ticketing System API", "status": "running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
