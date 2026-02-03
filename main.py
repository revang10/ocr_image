from fastapi import FastAPI
from routes.upload import router as upload_router

app = FastAPI(title="Document Image Validation API")

app.include_router(upload_router)
