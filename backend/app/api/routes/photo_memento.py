"""
Photo Memento API routes for heritage-style photo enhancement
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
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
        
        # Enhance the photo (returns bytes, style_name, and cloudinary_url)
        logger.info(f"Enhancing photo with {style.value} style")
        enhanced_bytes, style_name, cloudinary_url = await service.enhance_photo(photo_bytes, style.value)
        
        # Extract public_id from URL for potential deletion
        # URL format: https://res.cloudinary.com/{cloud_name}/image/upload/v{version}/{folder}/{public_id}.jpg
        public_id = cloudinary_url.split('/')[-1].split('.')[0]  # Get filename without extension
        full_public_id = f"smart-memento/photos/{public_id}"
        
        return PhotoEnhanceResponse(
            success=True,
            message=f"Photo enhanced with {style_name} style",
            style=style.value,
            photo_url=cloudinary_url,
            public_id=full_public_id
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


@router.delete("/photo/cleanup/{public_id:path}")
async def cleanup_photo(public_id: str):
    """
    Delete a photo from Cloudinary
    
    Args:
        public_id: The Cloudinary public_id of the photo to delete (e.g., smart-memento/photos/chinese_abc123)
    
    Returns:
        Success message
    """
    try:
        service = get_photo_service()
        success = service.delete_photo(public_id)
        
        if success:
            return {"success": True, "message": f"Photo deleted successfully from Cloudinary"}
        else:
            raise HTTPException(status_code=404, detail="Photo not found or already deleted")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting photo: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete photo: {str(e)}")
