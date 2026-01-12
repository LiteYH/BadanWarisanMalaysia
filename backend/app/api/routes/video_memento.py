"""
API routes for video memento generation
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
from pathlib import Path
import time

from app.services.video_service import video_service
from app.schemas.video_memento import (
    VideoGenerationRequest,
    VideoGenerationResponse,
    PromptSuggestionsResponse,
    SafetyCheckResult,
    VideoStyle
)

router = APIRouter(prefix="/video-memento", tags=["video-memento"])


@router.get("/suggestions", response_model=PromptSuggestionsResponse)
async def get_prompt_suggestions(category: Optional[str] = None):
    """
    Get Malaysian cultural prompt suggestions for video generation
    
    Args:
        category: Optional category filter (e.g., "Heritage Sites", "Food Culture")
        
    Returns:
        List of prompt suggestions
    """
    try:
        suggestions = video_service.get_prompt_suggestions(category=category)
        
        return PromptSuggestionsResponse(
            suggestions=suggestions,
            total=len(suggestions)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching suggestions: {str(e)}")


@router.post("/validate-prompt", response_model=SafetyCheckResult)
async def validate_prompt(prompt: str = Form(...)):
    """
    Validate prompt for content safety before video generation
    
    Args:
        prompt: User prompt to validate
        
    Returns:
        Safety check result
    """
    try:
        result = await video_service.validate_prompt_safety(prompt)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating prompt: {str(e)}")


@router.post("/generate", response_model=VideoGenerationResponse)
async def generate_video(
    image: UploadFile = File(..., description="Image file for video generation"),
    prompt: str = Form(..., min_length=5, max_length=500, description="Video generation prompt"),
    duration: int = Form(10, ge=10, le=20, description="Video duration in seconds"),
    style: VideoStyle = Form(VideoStyle.CINEMATIC, description="Video style preset")
):
    """
    Generate AI video from image and prompt using Gemini Veo 3
    
    Args:
        image: Uploaded image file
        prompt: User prompt for video generation
        duration: Video duration (10-20 seconds)
        style: Video style preset
        
    Returns:
        Video generation result with URL
    """
    start_time = time.time()
    
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Validate file size (max 10MB)
        contents = await image.read()
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image file too large (max 10MB)")
        
        # Step 1: Safety validation
        safety_result = await video_service.validate_prompt_safety(prompt)
        
        if not safety_result.is_safe:
            return VideoGenerationResponse(
                video_url=None,
                status="rejected",
                message=f"Content safety check failed: {safety_result.reason}",
                generation_time=time.time() - start_time,
                prompt_used=None
            )
        
        # Step 2: Enhance prompt
        enhanced_prompt = video_service.enhance_prompt(prompt, style)
        
        # Step 3: Generate video with Veo 3
        result = await video_service.generate_video_with_veo3(
            image_data=contents,
            prompt=enhanced_prompt,
            duration=duration,
            style=style
        )
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500, 
                detail=f"Video generation failed: {result.get('error', 'Unknown error')}"
            )
        
        # Step 4: Return result
        return VideoGenerationResponse(
            video_url=result.get("video_url"),
            status="completed",
            message="Video generated successfully!",
            description=result.get("description"),  # Include AI description
            generation_time=result.get("generation_time"),
            prompt_used=enhanced_prompt
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating video: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint for video memento service"""
    return {
        "status": "healthy",
        "service": "video-memento",
        "features": {
            "prompt_suggestions": True,
            "safety_validation": True,
            "video_generation": True,
            "veo3_enabled": True
        }
    }


@router.get("/videos/{video_filename}")
async def serve_video(video_filename: str):
    """
    Serve generated video files
    
    Args:
        video_filename: Name of the video file
        
    Returns:
        Video file response
    """
    video_path = Path("generated_videos") / video_filename
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=video_filename
    )
