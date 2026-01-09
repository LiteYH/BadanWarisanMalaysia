"""
Photo Memento API routes for heritage-style photo enhancement
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
import os
import tempfile
import uuid
from pathlib import Path
import logging
from typing import List

from app.schemas.photo_memento import (
    HeritageStyle,
    PhotoEnhanceResponse,
    StyleInfoResponse
)
from app.services.photo_service import get_photo_service

logger = logging.getLogger(__name__)

router = APIRouter()

# Create temp directory for storing enhanced photos
TEMP_DIR = Path(tempfile.gettempdir()) / "smart_memento_photos"
TEMP_DIR.mkdir(exist_ok=True)


@router.get("/photo/styles", response_model=List[StyleInfoResponse])
async def get_available_styles():
    """
    Get all available Malaysian heritage styles for photo enhancement
    
    Returns:
        List of available heritage styles with their descriptions
    """
    try:
        service = get_photo_service()
        styles = service.get_all_styles()
        return styles
    except Exception as e:
        logger.error(f"Error fetching styles: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch styles: {str(e)}")


@router.get("/photo/styles/{style}", response_model=StyleInfoResponse)
async def get_style_info(style: HeritageStyle):
    """
    Get detailed information about a specific heritage style
    
    Args:
        style: The heritage style (chinese, malay, or indian)
    
    Returns:
        Detailed information about the selected style
    """
    try:
        service = get_photo_service()
        style_info = service.get_style_info(style.value)
        return style_info
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching style info: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch style info: {str(e)}")


@router.post("/photo/enhance", response_model=PhotoEnhanceResponse)
async def enhance_photo(
    photo: UploadFile = File(..., description="Photo to enhance (JPEG or PNG)"),
    style: HeritageStyle = Form(..., description="Heritage style to apply")
):
    """
    Enhance a photo with Malaysian heritage style elements
    
    This endpoint takes a visitor's photo at a heritage site and enhances it
    with traditional Malaysian heritage style elements (Chinese, Malay, or Indian).
    The enhancement preserves the heritage building and the visitor's face while
    adding cultural decorative elements.
    
    Args:
        photo: The uploaded photo file
        style: The heritage style to apply (chinese, malay, or indian)
    
    Returns:
        Enhanced photo information including download link
    """
    try:
        # Validate file type
        if photo.content_type not in ["image/jpeg", "image/jpg", "image/png"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only JPEG and PNG images are supported."
            )
        
        # Read the uploaded photo
        photo_bytes = await photo.read()
        
        if len(photo_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Get the photo enhancement service
        service = get_photo_service()
        
        # Enhance the photo
        logger.info(f"Enhancing photo with {style.value} style")
        enhanced_bytes, style_name = await service.enhance_photo(photo_bytes, style.value)
        
        # Generate unique filename
        file_extension = photo.filename.split('.')[-1] if '.' in photo.filename else 'jpg'
        output_filename = f"enhanced_{style.value}_{uuid.uuid4().hex[:8]}.{file_extension}"
        output_path = TEMP_DIR / output_filename
        
        # Save the enhanced photo
        service.save_enhanced_photo(enhanced_bytes, str(output_path))
        
        return PhotoEnhanceResponse(
            success=True,
            message=f"Photo enhanced with {style_name} style",
            style=style.value,
            output_filename=output_filename
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error enhancing photo: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enhance photo: {str(e)}"
        )


@router.get("/photo/download/{filename}")
async def download_enhanced_photo(filename: str):
    """
    Download an enhanced photo
    
    Args:
        filename: The filename of the enhanced photo to download
    
    Returns:
        The enhanced photo file
    """
    try:
        file_path = TEMP_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Enhanced photo not found")
        
        return FileResponse(
            path=file_path,
            media_type="image/jpeg",
            filename=filename,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading photo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download photo: {str(e)}")


@router.delete("/photo/cleanup/{filename}")
async def cleanup_photo(filename: str):
    """
    Delete a temporary enhanced photo
    
    Args:
        filename: The filename of the photo to delete
    
    Returns:
        Success message
    """
    try:
        file_path = TEMP_DIR / filename
        
        if file_path.exists():
            os.remove(file_path)
            return {"success": True, "message": f"Photo {filename} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Photo not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting photo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete photo: {str(e)}")
