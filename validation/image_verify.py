from PIL import Image
import io
import cv2
import numpy as np

ALLOWED_TYPES = {"image.jpeg","image/png","image/webp","image/bmp"}
MAX_BYTE_SIZE = 5 * 1024 * 1024
MAX_PIXELS = 20_000_000


def tenengrad_score(gray):
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    return (gx**2 + gy**2).mean()

def laplacian_score(gray):
    return cv2.Laplacian(gray, cv2.CV_64F).var()


async def validate_img(file):
    """
    Validates an uploaded image:
    - MIME type
    - File size
    - Corruption
    - Resolution
    - Blur / quality
    """

    # 1. Checks if file is following the correct image file type

    if file.content_type not in ALLOWED_TYPES:
        raise ValueError("Invalid MIME type")

    contents = await file.read()# here its saved in byte objects 

    # 2. Check if the image size is under requirements

    if len(contents) > MAX_BYTE_SIZE:
        raise ValueError("File too large. Should be under 5 MB")
    

    # 3. Verify the file is not corrupted
    try:
        
        img = Image.open(io.BytesIO(contents)) #now its saved as pillow object so it knows if its aa jpg,jpeg or bmp etc 
        # Pillow maps the raw bytes to an object with specific attributes(it knows format mode and size)

        # Checks for corruption (if file name is renamed or actual format) 
        img.verify()

    except Exception:
        raise ValueError("Invalid image file")
    
    # 4. Image Resolution check

    img = Image.open(io.BytesIO(contents))
    if img.width * img.height > MAX_PIXELS:
        raise ValueError("Image resolution too large")
    
    # 5. DOCUMENT QUALITY CHECKS (NEW)
    # --------------------------------

    # Decode once using OpenCV
    np_img = np.frombuffer(contents, np.uint8)
    cv_img = cv2.imdecode(np_img, cv2.IMREAD_GRAYSCALE)

    if cv_img is None:
        raise ValueError("OpenCV failed to decode image")

    # Light denoising (safe for text)
    cv_img = cv2.GaussianBlur(cv_img, (3, 3), 0)

    ten = tenengrad_score(cv_img)
    lap = laplacian_score(cv_img)
    contrast = cv_img.std()
    brightness = cv_img.mean()

    # Thresholds tuned for Aadhaar / DL / RC
    if ten < 60:
        raise ValueError("Image too blurry for text")

    if lap < 120:
        raise ValueError("Motion blur detected")

    if contrast < 25:
        raise ValueError("Low contrast – text unreadable")

    if not (60 <= brightness <= 200):
        raise ValueError("Poor lighting conditions")

    # Passed all checks
    return True







    

    




