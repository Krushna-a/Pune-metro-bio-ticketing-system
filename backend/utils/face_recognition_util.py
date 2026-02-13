import numpy as np
from PIL import Image
import io
import cv2

class FaceRecognitionUtil:
    def __init__(self, tolerance=0.6):
        self.tolerance = tolerance
        # Load Haar Cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    def detect_faces(self, image_data: bytes):
        """Detect all faces in the image and return their locations"""
        try:
            # Load image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to numpy array for OpenCV
            img_array = np.array(image)
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # Detect faces with optimized parameters for better accuracy
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(60, 60),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            return faces, img_array
            
        except Exception as e:
            print(f"Error detecting faces: {e}")
            return None, None
    
    def generate_encoding(self, image_data: bytes):
        """Generate face encoding from image data with multi-face detection"""
        try:
            # Detect faces first
            faces, img_array = self.detect_faces(image_data)
            
            if faces is None or len(faces) == 0:
                print("No face detected in image")
                return None
            
            if len(faces) > 1:
                print(f"Multiple faces detected ({len(faces)}). Please ensure only one person in frame.")
                return None
            
            # Extract the single face region
            (x, y, w, h) = faces[0]
            
            # Add padding around face (20% on each side)
            padding = int(max(w, h) * 0.2)
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(img_array.shape[1], x + w + padding)
            y2 = min(img_array.shape[0], y + h + padding)
            
            face_region = img_array[y1:y2, x1:x2]
            
            # Convert to PIL Image
            face_image = Image.fromarray(face_region)
            
            # Resize to standard size for consistent comparison
            face_image = face_image.resize((128, 128), Image.Resampling.LANCZOS)
            
            # Convert to numpy array
            face_array = np.array(face_image, dtype=np.float32)
            
            encoding = []
            
            # 1. Multi-scale color histogram features (improved accuracy)
            for channel in range(3):
                # Fine-grained histogram
                hist, _ = np.histogram(face_array[:,:,channel], bins=64, range=(0, 256))
                hist = hist / (hist.sum() + 1e-6)
                encoding.extend(hist.tolist())
            
            # 2. Local Binary Pattern-like features (texture)
            gray_face = cv2.cvtColor(face_array.astype(np.uint8), cv2.COLOR_RGB2GRAY)
            
            # Divide into 16x16 grid for fine-grained spatial features
            grid_size = 16
            cell_h = 128 // grid_size
            cell_w = 128 // grid_size
            
            for i in range(grid_size):
                for j in range(grid_size):
                    cell = face_array[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                    cell_gray = gray_face[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                    
                    # Color statistics
                    for channel in range(3):
                        cell_channel = cell[:,:,channel]
                        encoding.append(cell_channel.mean())
                        encoding.append(cell_channel.std())
                    
                    # Texture statistics
                    encoding.append(cell_gray.mean())
                    encoding.append(cell_gray.std())
            
            # 3. Gradient features (edge detection)
            gray_float = gray_face.astype(np.float32)
            
            # Sobel operators for better edge detection
            sobelx = cv2.Sobel(gray_float, cv2.CV_32F, 1, 0, ksize=3)
            sobely = cv2.Sobel(gray_float, cv2.CV_32F, 0, 1, ksize=3)
            
            # Gradient magnitude and direction
            magnitude = np.sqrt(sobelx**2 + sobely**2)
            direction = np.arctan2(sobely, sobelx)
            
            # Histogram of oriented gradients (HOG-like)
            mag_hist, _ = np.histogram(magnitude, bins=32, range=(0, 255))
            mag_hist = mag_hist / (mag_hist.sum() + 1e-6)
            encoding.extend(mag_hist.tolist())
            
            dir_hist, _ = np.histogram(direction, bins=32, range=(-np.pi, np.pi))
            dir_hist = dir_hist / (dir_hist.sum() + 1e-6)
            encoding.extend(dir_hist.tolist())
            
            # 4. Facial region-specific features (eyes, nose, mouth areas)
            # Upper half (eyes region)
            upper_half = face_array[:64, :, :]
            for channel in range(3):
                hist, _ = np.histogram(upper_half[:,:,channel], bins=32, range=(0, 256))
                hist = hist / (hist.sum() + 1e-6)
                encoding.extend(hist.tolist())
            
            # Lower half (nose and mouth region)
            lower_half = face_array[64:, :, :]
            for channel in range(3):
                hist, _ = np.histogram(lower_half[:,:,channel], bins=32, range=(0, 256))
                hist = hist / (hist.sum() + 1e-6)
                encoding.extend(hist.tolist())
            
            # 5. Center region (most important facial features)
            center_size = 80
            start = (128 - center_size) // 2
            center_region = face_array[start:start+center_size, start:start+center_size]
            
            for channel in range(3):
                center_channel = center_region[:,:,channel]
                hist, _ = np.histogram(center_channel, bins=32, range=(0, 256))
                hist = hist / (hist.sum() + 1e-6)
                encoding.extend(hist.tolist())
            
            # 6. Frequency domain features (DCT)
            gray_dct = cv2.dct(gray_float)
            # Take low-frequency components (top-left 16x16)
            dct_features = gray_dct[:16, :16].flatten()
            encoding.extend(dct_features.tolist())
            
            # Convert to numpy array
            encoding = np.array(encoding, dtype=np.float32)
            
            # Ensure fixed dimension (1024 for higher accuracy)
            target_dim = 1024
            if len(encoding) < target_dim:
                padding = np.zeros(target_dim - len(encoding), dtype=np.float32)
                encoding = np.concatenate([encoding, padding])
            elif len(encoding) > target_dim:
                encoding = encoding[:target_dim]
            
            # L2 normalization for better comparison
            norm = np.linalg.norm(encoding)
            if norm > 0:
                encoding = encoding / norm
            
            print(f"Generated encoding with dimension: {len(encoding)}")
            return encoding.tolist()
            
        except Exception as e:
            print(f"Error generating encoding: {e}")
            return None
    
    def compare_faces(self, stored_encoding, captured_encoding, tolerance=None):
        """Compare two face encodings using multiple similarity metrics for high accuracy"""
        if tolerance is None:
            tolerance = self.tolerance
        
        stored_array = np.array(stored_encoding, dtype=np.float32)
        captured_array = np.array(captured_encoding, dtype=np.float32)
        
        # Ensure both arrays have the same dimension
        target_dim = 1024
        if len(stored_array) != target_dim:
            if len(stored_array) < target_dim:
                stored_array = np.pad(stored_array, (0, target_dim - len(stored_array)))
            else:
                stored_array = stored_array[:target_dim]
        
        if len(captured_array) != target_dim:
            if len(captured_array) < target_dim:
                captured_array = np.pad(captured_array, (0, target_dim - len(captured_array)))
            else:
                captured_array = captured_array[:target_dim]
        
        # Normalize both vectors
        stored_norm = np.linalg.norm(stored_array)
        captured_norm = np.linalg.norm(captured_array)
        
        if stored_norm > 0:
            stored_array = stored_array / stored_norm
        if captured_norm > 0:
            captured_array = captured_array / captured_norm
        
        # 1. Cosine similarity (primary metric)
        cosine_similarity = np.dot(stored_array, captured_array)
        
        # 2. Euclidean distance (secondary metric)
        euclidean_distance = np.linalg.norm(stored_array - captured_array)
        
        # 3. Correlation coefficient (tertiary metric)
        correlation = np.corrcoef(stored_array, captured_array)[0, 1]
        
        # Optimized thresholds for high accuracy and fast matching
        cosine_threshold = 0.92      # High similarity required
        distance_threshold = 0.4     # Low distance required
        correlation_threshold = 0.85  # High correlation required
        
        # All three metrics must pass for a match (strict verification)
        is_match = (
            cosine_similarity >= cosine_threshold and 
            euclidean_distance <= distance_threshold and
            correlation >= correlation_threshold
        )
        
        print(f"Face comparison metrics:")
        print(f"  Cosine similarity: {cosine_similarity:.4f} (threshold: {cosine_threshold})")
        print(f"  Euclidean distance: {euclidean_distance:.4f} (threshold: {distance_threshold})")
        print(f"  Correlation: {correlation:.4f} (threshold: {correlation_threshold})")
        print(f"  Match result: {is_match}")
        
        return is_match
    
    def detect_multiple_faces_info(self, image_data: bytes):
        """Detect and return information about all faces in the image"""
        faces, img_array = self.detect_faces(image_data)
        
        if faces is None:
            return {"count": 0, "faces": [], "error": "Could not process image"}
        
        face_info = []
        for i, (x, y, w, h) in enumerate(faces):
            face_info.append({
                "face_id": i + 1,
                "position": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                "center": {"x": int(x + w/2), "y": int(y + h/2)}
            })
        
        return {
            "count": len(faces),
            "faces": face_info,
            "image_dimensions": {"width": img_array.shape[1], "height": img_array.shape[0]}
        }
