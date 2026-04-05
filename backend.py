"""
FastAPI Backend for Auto-PPT Agent
Provides REST API for generating presentations
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os
import uuid
from api import generate_presentation

app = FastAPI(title="Auto-PPT Agent API", version="1.0.0")

class PresentationRequest(BaseModel):
    prompt: str
    num_slides: Optional[int] = 7
    template: Optional[str] = None
    enrich_content: Optional[bool] = True

class PresentationResponse(BaseModel):
    success: bool
    output_path: str
    num_slides: int
    template: str
    duration_s: float
    errors: list[str] = []

@app.post("/generate", response_model=PresentationResponse)
async def generate_presentation_endpoint(request: PresentationRequest):
    """Generate a presentation from the given prompt."""
    try:
        result = generate_presentation(
            prompt=request.prompt,
            num_slides=request.num_slides,
            template=request.template,
            enrich_content=request.enrich_content
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Generation failed"))
        
        return PresentationResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_presentation(filename: str):
    """Download a generated presentation file."""
    file_path = os.path.join("output/generated_ppt", filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)