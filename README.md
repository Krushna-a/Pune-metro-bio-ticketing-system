# 🚇 Smart Metro Face Ticketing System

A privacy-first metro ticketing system using facial recognition for seamless entry and exit verification.

## 🎯 Features

- **Paperless Ticketing**: Book tickets digitally with face as your ticket
- **Facial Recognition**: Secure entry/exit verification using face encodings
- **Privacy Protection**: Automatic deletion of biometric data after journey completion
- **Encrypted Storage**: All face encodings stored with AES encryption
- **Real-time Verification**: Fast face matching at entry and exit gates

## 🛠 Technology Stack

### Backend
- Python 3.8+
- FastAPI (REST API)
- MongoDB (Database)
- face_recognition library (Facial recognition)
- OpenCV (Image processing)
- Cryptography (AES encryption)

### Frontend
- HTML5/CSS3/JavaScript
- WebRTC (Camera access)
- Fetch API

## 📋 Prerequisites

- Python 3.8 or higher
- MongoDB installed and running
- Webcam for face capture
- CMake (required for face_recognition library)

## 🚀 Installation

### 1. Clone the repository
```bash
cd metro-ticket-system
```

### 2. Install MongoDB
Download and install from: https://www.mongodb.com/try/download/community

Start MongoDB:
```bash
mongod
```

### 3. Install Python dependencies
```bash
cd backend
pip install -r requirements.txt
```

**Note**: Installing `face_recognition` requires CMake and dlib. On Windows:
```bash
pip install cmake
pip install dlib
pip install face-recognition
```

### 4. Configure environment
```bash
copy .env.example .env
```

Edit `.env` if needed (default MongoDB URL: mongodb://localhost:27017)

## ▶️ Running the Application

### Start Backend Server
```bash
cd backend
python main.py
```

Backend runs at: http://localhost:8000

### Start Frontend
Open `frontend/index.html` in a web browser or use a simple HTTP server:
```bash
cd frontend
python -m http.server 3000
```

Frontend runs at: http://localhost:3000

## 📖 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

**Create Ticket**
```
POST /api/create-ticket
Form Data:
  - passenger_id: string
  - source_station: string
  - destination_station: string
  - fare: float
  - face_image: file
```

**Verify Entry**
```
POST /api/verify-entry
Form Data:
  - face_image: file
```

**Verify Exit**
```
POST /api/verify-exit
Form Data:
  - face_image: file
```

**Get Ticket Status**
```
GET /api/ticket/{ticket_id}
```

## 🔒 Privacy & Security

1. **No Raw Images Stored**: Only mathematical face encodings are stored
2. **Encryption**: All face encodings encrypted with Fernet (AES-128)
3. **Auto-Deletion**: Biometric data deleted immediately after exit verification
4. **Single Face Detection**: System rejects images with no face or multiple faces
5. **Secure Comparison**: Face matching done in-memory without exposing data

## 🧪 Testing Scenarios

### Valid Flow
1. Book ticket with face capture
2. Verify entry with same face → Success
3. Verify exit with same face → Success + Data deleted

### Error Scenarios
- No face detected in image
- Multiple faces in image
- Face doesn't match any active ticket
- Ticket already completed

## 📁 Project Structure

```
metro-ticket-system/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── routes/
│   │   ├── ticket_routes.py    # Ticket creation endpoints
│   │   └── verification_routes.py  # Entry/exit verification
│   ├── services/
│   │   ├── ticket_service.py   # Ticket business logic
│   │   └── verification_service.py  # Verification logic
│   ├── models/
│   │   └── ticket.py           # Pydantic models
│   ├── utils/
│   │   ├── database.py         # MongoDB operations
│   │   ├── face_recognition_util.py  # Face encoding/matching
│   │   └── encryption_util.py  # AES encryption
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html              # Main UI
│   ├── styles.css              # Styling
│   └── script.js               # Frontend logic
├── database/
│   └── schema.md               # Database schema
└── README.md
```

## 🔧 Configuration

### MongoDB Connection
Edit `backend/.env`:
```
MONGO_URL=mongodb://localhost:27017
```

### Face Recognition Tolerance
Edit `backend/utils/face_recognition_util.py`:
```python
def __init__(self, tolerance=0.6):  # Lower = stricter matching
```

## 🐛 Troubleshooting

**face_recognition installation fails**
- Install CMake: `pip install cmake`
- Install Visual Studio Build Tools (Windows)
- Try: `pip install dlib` first

**MongoDB connection error**
- Ensure MongoDB is running: `mongod`
- Check connection string in `.env`

**Camera not working**
- Use HTTPS or localhost
- Grant camera permissions in browser
- Check if camera is being used by another app

## 📝 License

MIT License - Feel free to use for educational purposes

## 🤝 Contributing

This is a demonstration project. For production use, consider:
- Adding authentication/authorization
- Implementing rate limiting
- Adding logging and monitoring
- Using HTTPS
- Adding anti-spoofing detection
- Implementing payment gateway integration
