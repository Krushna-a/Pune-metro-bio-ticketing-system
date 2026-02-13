# 🚀 Smart Metro Ticketing System - Now Running!

## ✅ Services Status

### Backend API Server
- **Status**: ✅ Running
- **URL**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Technology**: FastAPI + Python

### Frontend Web App
- **Status**: ✅ Running  
- **URL**: http://localhost:3000
- **Technology**: HTML/CSS/JavaScript

### Database
- **Status**: ✅ Running
- **Type**: MongoDB
- **Port**: 27017

## 🎯 How to Use

### 1. Open the Application
Visit: **http://localhost:3000**

### 2. Book a Ticket
- Click "Book Ticket" tab
- Fill in:
  - Passenger ID (e.g., "PASS001")
  - Source Station (e.g., "Central Station")
  - Destination Station (e.g., "Airport Station")
  - Fare (e.g., 50)
- Click "Start Camera" to activate webcam
- Click "Capture Face" to take your photo
- Click "Create Ticket"
- Save the Ticket ID shown!

### 3. Entry Gate Verification
- Click "Entry Gate" tab
- Click "Start Camera"
- Click "Verify Entry"
- System will match your face with active tickets

### 4. Exit Gate Verification
- Click "Exit Gate" tab
- Click "Start Camera"
- Click "Verify Exit"
- Journey completes and biometric data is deleted

### 5. Check Ticket Status
- Click "Check Status" tab
- Enter your Ticket ID
- Click "Check Status"

## 🔧 API Endpoints

Test the API directly at: http://localhost:8000/docs

Key endpoints:
- `POST /api/create-ticket` - Create new ticket
- `POST /api/verify-entry` - Verify at entry gate
- `POST /api/verify-exit` - Verify at exit gate
- `GET /api/ticket/{ticket_id}` - Get ticket status

## 📝 Important Notes

### Current Implementation
- Using simplified face encoding (hash-based)
- For full facial recognition, install Visual Studio C++ Build Tools and run:
  ```bash
  pip install cmake dlib face-recognition opencv-python
  ```
- Current version works for demo purposes with image matching

### Privacy Features
- ✅ No raw images stored
- ✅ Only encrypted encodings saved
- ✅ Biometric data auto-deleted after exit
- ✅ Secure AES encryption

## 🛑 Stop the Servers

To stop the running servers, use Ctrl+C in the terminals or stop the processes.

## 🐛 Troubleshooting

**Camera not working?**
- Grant camera permissions in browser
- Use HTTPS or localhost only
- Check if another app is using the camera

**API not responding?**
- Check backend is running at http://localhost:8000
- Verify MongoDB is running

**CORS errors?**
- Backend has CORS enabled for all origins
- Try refreshing the page

## 📊 Test Data Examples

```
Passenger ID: PASS001
Source: Central Station
Destination: Airport Station  
Fare: 50

Passenger ID: PASS002
Source: North Station
Destination: South Station
Fare: 35
```

Enjoy your Smart Metro Ticketing System! 🚇
