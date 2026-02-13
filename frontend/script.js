const API_URL = "http://localhost:8000/api";
let currentStream = null;
let capturedImages = {};
let cameraStreams = {};
let selectedStation = null;
let selectedFare = null;
let faceDetectionIntervals = {}; // Track face detection intervals

// Speech synthesis for voice feedback
function speak(message) {
  if ("speechSynthesis" in window) {
    const utterance = new SpeechSynthesisUtterance(message);
    utterance.lang = "en-IN";
    utterance.rate = 0.9;
    utterance.pitch = 1;
    speechSynthesis.speak(utterance);
  }
}

// Tab switching
function showTab(tabName) {
  document.querySelectorAll(".tab-content").forEach((tab) => {
    tab.classList.remove("active");
  });
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.classList.remove("active");
  });

  document.getElementById(tabName).classList.add("active");
  event.target.classList.add("active");

  // Auto-start camera for the active tab
  const videoTypes = {
    booking: "booking",
    entry: "entry",
    exit: "exit",
  };

  if (videoTypes[tabName]) {
    setTimeout(() => startCamera(videoTypes[tabName]), 100);
  }
}

// Camera functions - Always keep camera on
async function startCamera(type) {
  try {
    // If camera already running for this type, don't restart
    if (cameraStreams[type]) {
      return;
    }

    const video = document.getElementById(`${type}Video`);
    const stream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 1280 },
        height: { ideal: 720 },
        facingMode: "user",
      },
    });
    video.srcObject = stream;
    cameraStreams[type] = stream;

    // Auto-play video
    video.play();

    // Wait for video to be ready
    video.onloadedmetadata = () => {
      // Start real-time face detection
      startFaceDetection(type);
    };
  } catch (error) {
    showResult(
      `${type}Result`,
      "Error accessing camera: " + error.message,
      "error",
    );
  }
}

// Real-time face detection and rectangle drawing
function startFaceDetection(type) {
  // Clear any existing interval
  if (faceDetectionIntervals[type]) {
    clearInterval(faceDetectionIntervals[type]);
  }

  const video = document.getElementById(`${type}Video`);
  const overlay = document.getElementById(`${type}Overlay`);
  const ctx = overlay.getContext("2d");

  // Set canvas size to match video
  const updateCanvasSize = () => {
    const rect = video.getBoundingClientRect();
    overlay.width = video.videoWidth;
    overlay.height = video.videoHeight;
    overlay.style.width = rect.width + "px";
    overlay.style.height = rect.height + "px";
  };

  // Update canvas size initially and on resize
  updateCanvasSize();
  video.addEventListener('loadedmetadata', updateCanvasSize);

  // Detect faces every 500ms
  faceDetectionIntervals[type] = setInterval(async () => {
    if (video.readyState === video.HAVE_ENOUGH_DATA) {
      updateCanvasSize(); // Update size before each detection
      await detectAndDrawFaces(type, video, overlay, ctx);
    }
  }, 500);
}

// Detect faces and draw rectangles
async function detectAndDrawFaces(type, video, overlay, ctx) {
  try {
    // Capture current frame
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    context.drawImage(video, 0, 0);

    // Convert to blob
    const blob = await new Promise((resolve) => {
      canvas.toBlob(resolve, "image/jpeg", 0.8);
    });

    // Detect faces
    const formData = new FormData();
    formData.append("face_image", blob, "face.jpg");

    const response = await fetch(`${API_URL}/detect-faces`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    // Clear previous drawings
    ctx.clearRect(0, 0, overlay.width, overlay.height);

    // Draw rectangles around detected faces
    if (data.faces && data.faces.length > 0) {
      data.faces.forEach((face) => {
        const { x, y, width, height } = face.position;

        // Calculate scale factors based on actual video dimensions
        const scaleX = video.videoWidth / data.image_dimensions.width;
        const scaleY = video.videoHeight / data.image_dimensions.height;

        // Scale the face coordinates
        const scaledX = x * scaleX;
        const scaledY = y * scaleY;
        const scaledWidth = width * scaleX;
        const scaledHeight = height * scaleY;

        // Choose color based on face count
        if (data.count === 1) {
          // Green for single face (good)
          ctx.strokeStyle = "#4CAF50";
          ctx.lineWidth = 3;
        } else {
          // Red for multiple faces (bad)
          ctx.strokeStyle = "#f44336";
          ctx.lineWidth = 3;
        }

        // Draw rectangle
        ctx.strokeRect(scaledX, scaledY, scaledWidth, scaledHeight);

        // Draw face ID label with background
        ctx.fillStyle = ctx.strokeStyle;
        ctx.font = "bold 16px Arial";
        const label = `Face ${face.face_id}`;
        const textMetrics = ctx.measureText(label);
        const textHeight = 20;
        
        // Draw background for text
        ctx.fillRect(scaledX, scaledY - textHeight - 5, textMetrics.width + 10, textHeight + 5);
        
        // Draw text
        ctx.fillStyle = "white";
        ctx.fillText(label, scaledX + 5, scaledY - 10);
      });
    }
  } catch (error) {
    // Silently fail - don't interrupt user experience
    console.error("Face detection error:", error);
  }
}

// Stop face detection when switching tabs
function stopFaceDetection(type) {
  if (faceDetectionIntervals[type]) {
    clearInterval(faceDetectionIntervals[type]);
    delete faceDetectionIntervals[type];
  }

  // Clear overlay
  const overlay = document.getElementById(`${type}Overlay`);
  if (overlay) {
    const ctx = overlay.getContext("2d");
    ctx.clearRect(0, 0, overlay.width, overlay.height);
  }
}

// Initialize cameras on page load
window.addEventListener("DOMContentLoaded", () => {
  // Start with booking tab camera
  setTimeout(() => startCamera("booking"), 500);

  // Setup station selection
  setupStationSelection();
});

// Station selection with 1-click booking
function setupStationSelection() {
  const stationBoxes = document.querySelectorAll(".station-box");

  stationBoxes.forEach((box) => {
    box.addEventListener("click", async function () {
      // Remove previous selection
      stationBoxes.forEach((b) => b.classList.remove("selected"));

      // Mark as selected
      this.classList.add("selected");

      selectedStation = this.dataset.station;
      selectedFare = this.dataset.fare;

      // Update fare and destination display
      document.getElementById("fareDisplay").textContent = `₹${selectedFare}`;
      document.getElementById("destinationDisplay").textContent =
        selectedStation;

      // Show loading message
      showResult(
        "bookingResult",
        `Capturing face for ${selectedStation}...`,
        "info",
      );

      // Wait a moment for user to look at camera
      await new Promise((resolve) => setTimeout(resolve, 1000));

      // Automatically capture and create ticket
      await captureAndBookTicket();
    });
  });
}

// Capture face and book ticket in one action
async function captureAndBookTicket() {
  try {
    const video = document.getElementById("bookingVideo");
    const canvas = document.getElementById("bookingCanvas");
    const context = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);

    // Convert canvas to blob
    const blob = await new Promise((resolve) => {
      canvas.toBlob(resolve, "image/jpeg", 0.95);
    });

    // First, check for multiple faces
    const faceCheckForm = new FormData();
    faceCheckForm.append("face_image", blob, "face.jpg");

    showResult("bookingResult", "Detecting faces...", "info");

    const faceCheckResponse = await fetch(`${API_URL}/detect-faces`, {
      method: "POST",
      body: faceCheckForm,
    });

    const faceData = await faceCheckResponse.json();

    // Reject if multiple faces detected
    if (faceData.count === 0) {
      showResult(
        "bookingResult",
        " No face detected. Please position your face in the camera.",
        "error",
      );
      speak("Booking failed. Please try again.");
      return;
    } else if (faceData.count > 1) {
      showResult(
        "bookingResult",
        ` Multiple faces detected (${faceData.count} people). Please ensure only one person in frame.`,
        "error",
      );
      speak("Booking failed. Please try again.");
      return;
    }

    // Generate passenger ID
    const passengerId = "PASS" + Date.now().toString().slice(-6);

    // Create form data
    const formData = new FormData();
    formData.append("passenger_id", passengerId);
    formData.append("source_station", "Swargate");
    formData.append("destination_station", selectedStation);
    formData.append("fare", selectedFare);
    formData.append("face_image", blob, "face.jpg");

    // Show processing message
    showResult("bookingResult", "Processing your ticket...", "info");

    // Send to API
    const response = await fetch(`${API_URL}/create-ticket`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (response.ok) {
      // Success message
      const message = `Ticket Confirmed!<br>
        Have a pleasant journey!`;

      showResult("bookingResult", message, "success");

      // Voice confirmation - ONLY "Ticket confirmed"
      speak("Ticket confirmed");

      // Clear selection after 3 seconds
      setTimeout(() => {
        document
          .querySelectorAll(".station-box")
          .forEach((b) => b.classList.remove("selected"));
        selectedStation = null;
        selectedFare = null;
        document.getElementById("fareDisplay").textContent = "₹0";
        document.getElementById("destinationDisplay").textContent =
          "Select Station";
      }, 3000);
    } else {
      showResult(
        "bookingResult",
        ` ${data.detail || "Error creating ticket"}`,
        "error",
      );
      // Voice for failure
      speak("Booking failed. Please try again.");
    }
  } catch (error) {
    showResult("bookingResult", ` Network error: ${error.message}`, "error");
    // Voice for failure
    speak("Booking failed. Please try again.");
  }
}

// Entry verification
async function verifyEntry() {
  const video = document.getElementById("entryVideo");
  const canvas = document.getElementById("entryCanvas");
  const context = canvas.getContext("2d");

  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  context.drawImage(video, 0, 0);

  showResult("entryResult", "Detecting faces...", "info");

  canvas.toBlob(async (blob) => {
    try {
      // First, check for multiple faces
      const faceCheckForm = new FormData();
      faceCheckForm.append("face_image", blob, "face.jpg");

      const faceCheckResponse = await fetch(`${API_URL}/detect-faces`, {
        method: "POST",
        body: faceCheckForm,
      });

      const faceData = await faceCheckResponse.json();

      // Reject if multiple faces detected
      if (faceData.count === 0) {
        showResult(
          "entryResult",
          " No face detected. Please position your face in the camera.",
          "error",
        );
        speak("Please try again.");
        return;
      } else if (faceData.count > 1) {
        showResult(
          "entryResult",
          ` Multiple faces detected (${faceData.count} people). Please ensure only one person in frame.`,
          "error",
        );
        speak("Please try again.");
        return;
      }

      // Proceed with verification
      showResult("entryResult", "Verifying your identity...", "info");

      const formData = new FormData();
      formData.append("face_image", blob, "face.jpg");

      const response = await fetch(`${API_URL}/verify-entry`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (response.ok && data.success) {
        const message = `Welcome to Pune Metro!<br>
          Enjoy your journey!`;

        showResult("entryResult", message, "success");
        // Voice - ONLY "Welcome to Pune Metro"
        speak("Welcome to Pune Metro");
      } else {
        showResult("entryResult", ` ${data.message || data.detail}`, "error");
        // Voice for failure
        speak("Please try again.");
      }
    } catch (error) {
      showResult("entryResult", ` Network error: ${error.message}`, "error");
      // Voice for failure
      speak("Please try again.");
    }
  }, "image/jpeg");
}

// Exit verification
async function verifyExit() {
  const video = document.getElementById("exitVideo");
  const canvas = document.getElementById("exitCanvas");
  const context = canvas.getContext("2d");

  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  context.drawImage(video, 0, 0);

  showResult("exitResult", "Detecting faces...", "info");

  canvas.toBlob(async (blob) => {
    try {
      // First, check for multiple faces
      const faceCheckForm = new FormData();
      faceCheckForm.append("face_image", blob, "face.jpg");

      const faceCheckResponse = await fetch(`${API_URL}/detect-faces`, {
        method: "POST",
        body: faceCheckForm,
      });

      const faceData = await faceCheckResponse.json();

      // Reject if multiple faces detected
      if (faceData.count === 0) {
        showResult(
          "exitResult",
          " No face detected. Please position your face in the camera.",
          "error",
        );
        speak("Please try again.");
        return;
      } else if (faceData.count > 1) {
        showResult(
          "exitResult",
          ` Multiple faces detected (${faceData.count} people). Please ensure only one person in frame.`,
          "error",
        );
        speak("Please try again.");
        return;
      }

      // Proceed with verification
      showResult("exitResult", "Verifying exit...", "info");

      const formData = new FormData();
      formData.append("face_image", blob, "face.jpg");

      const response = await fetch(`${API_URL}/verify-exit`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (response.ok && data.success) {
        const message = `Journey Completed!<br>
          Thank you for visiting Pune Metro!`;

        showResult("exitResult", message, "success");
        // Voice - ONLY "Thank you for using Pune Metro"
        speak("Thank you for visiting Pune Metro");
      } else {
        const errorMsg = data.message || data.detail;
        showResult("exitResult", ` ${errorMsg}`, "error");
        // Voice for failure
        speak("Please try again.");
      }
    } catch (error) {
      showResult("exitResult", ` Network error: ${error.message}`, "error");
      // Voice for failure
      speak("Please try again.");
    }
  }, "image/jpeg");
}

// Check ticket status
async function checkStatus() {
  const ticketId = document.getElementById("ticketId").value;

  if (!ticketId) {
    showResult("statusResult", " Please enter a ticket ID", "error");
    return;
  }

  showResult("statusResult", "Checking ticket status...", "info");

  try {
    const response = await fetch(`${API_URL}/ticket/${ticketId}`);
    const data = await response.json();

    if (response.ok) {
      const message = `Ticket Information<br>
        Status: <strong>${data.journey_status}</strong>`;

      showResult("statusResult", message, "info");
    } else {
      showResult(
        "statusResult",
        ` ${data.detail || "Ticket not found"}`,
        "error",
      );
    }
  } catch (error) {
    showResult("statusResult", ` Network error: ${error.message}`, "error");
  }
}

// Show result message
function showResult(elementId, message, type) {
  const resultDiv = document.getElementById(elementId);
  resultDiv.innerHTML = message;
  resultDiv.className = `result ${type}`;
}
