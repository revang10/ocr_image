from fastapi import APIRouter, UploadFile, File, HTTPException
from validation.image_verify import validate_img

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("/")
async def upload_image(file: UploadFile = File(...)):
    try:
        await validate_img(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "filename": file.filename,
        "status": "Accepted",
        "message": "Image passed all document validation checks"
    }
