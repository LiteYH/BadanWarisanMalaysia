"""
Cloudinary service for cloud-based image and video storage
"""
import cloudinary
import cloudinary.uploader
import cloudinary.api
from io import BytesIO
import logging
from typing import Optional, Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class CloudinaryService:
    """Service for uploading and managing media files on Cloudinary"""
    
    def __init__(self):
        """Initialize Cloudinary configuration"""
        if not all([
            settings.CLOUDINARY_CLOUD_NAME,
            settings.CLOUDINARY_API_KEY,
            settings.CLOUDINARY_API_SECRET
        ]):
            raise ValueError(
                "Cloudinary credentials not configured. Please set "
                "CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET "
                "in your environment variables."
            )
        
        # Configure Cloudinary
        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True
        )
        
        logger.info(f"Cloudinary service initialized for cloud: {settings.CLOUDINARY_CLOUD_NAME}")
    
    def upload_image(
        self, 
        image_bytes: bytes, 
        public_id: Optional[str] = None,
        folder: str = "smart-memento/photos",
        tags: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Upload an image to Cloudinary
        
        Args:
            image_bytes: Image data as bytes
            public_id: Optional custom public ID (filename without extension)
            folder: Cloudinary folder path
            tags: Optional list of tags for organization
            
        Returns:
            Dictionary with upload result including 'url' and 'public_id'
        """
        try:
            upload_params = {
                "folder": folder,
                "resource_type": "image",
                "format": "jpg",
                "quality": "auto:good",
                "fetch_format": "auto"
            }
            
            if public_id:
                upload_params["public_id"] = public_id
            
            if tags:
                upload_params["tags"] = tags
            
            # Upload image
            result = cloudinary.uploader.upload(
                BytesIO(image_bytes),
                **upload_params
            )
            
            logger.info(f"Image uploaded successfully: {result['public_id']}")
            
            return {
                "url": result["secure_url"],
                "public_id": result["public_id"],
                "format": result["format"],
                "width": result["width"],
                "height": result["height"],
                "bytes": result["bytes"]
            }
            
        except Exception as e:
            logger.error(f"Error uploading image to Cloudinary: {str(e)}")
            raise Exception(f"Failed to upload image to Cloudinary: {str(e)}")
    
    def upload_video(
        self, 
        video_path: str,
        public_id: Optional[str] = None,
        folder: str = "smart-memento/videos",
        tags: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Upload a video file to Cloudinary
        
        Args:
            video_path: Path to the video file
            public_id: Optional custom public ID (filename without extension)
            folder: Cloudinary folder path
            tags: Optional list of tags for organization
            
        Returns:
            Dictionary with upload result including 'url' and 'public_id'
        """
        try:
            upload_params = {
                "folder": folder,
                "resource_type": "video",
                "format": "mp4",
                "quality": "auto:good"
            }
            
            if public_id:
                upload_params["public_id"] = public_id
            
            if tags:
                upload_params["tags"] = tags
            
            # Upload video
            result = cloudinary.uploader.upload(
                video_path,
                **upload_params
            )
            
            logger.info(f"Video uploaded successfully: {result['public_id']}")
            
            return {
                "url": result["secure_url"],
                "public_id": result["public_id"],
                "format": result["format"],
                "width": result.get("width"),
                "height": result.get("height"),
                "duration": result.get("duration"),
                "bytes": result["bytes"]
            }
            
        except Exception as e:
            logger.error(f"Error uploading video to Cloudinary: {str(e)}")
            raise Exception(f"Failed to upload video to Cloudinary: {str(e)}")
    
    def delete_resource(self, public_id: str, resource_type: str = "image") -> bool:
        """
        Delete a resource from Cloudinary
        
        Args:
            public_id: The public ID of the resource to delete
            resource_type: Type of resource ('image' or 'video')
            
        Returns:
            True if deletion was successful
        """
        try:
            result = cloudinary.uploader.destroy(
                public_id,
                resource_type=resource_type
            )
            
            if result.get("result") == "ok":
                logger.info(f"Resource deleted successfully: {public_id}")
                return True
            else:
                logger.warning(f"Resource deletion failed: {public_id} - {result}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting resource from Cloudinary: {str(e)}")
            return False
    
    def get_resource_info(self, public_id: str, resource_type: str = "image") -> Optional[Dict[str, Any]]:
        """
        Get information about a resource
        
        Args:
            public_id: The public ID of the resource
            resource_type: Type of resource ('image' or 'video')
            
        Returns:
            Dictionary with resource information or None if not found
        """
        try:
            result = cloudinary.api.resource(
                public_id,
                resource_type=resource_type
            )
            
            return {
                "url": result["secure_url"],
                "public_id": result["public_id"],
                "format": result["format"],
                "created_at": result["created_at"],
                "bytes": result["bytes"]
            }
            
        except Exception as e:
            logger.error(f"Error getting resource info: {str(e)}")
            return None


# Global service instance
_cloudinary_service = None


def get_cloudinary_service() -> CloudinaryService:
    """Get or create the Cloudinary service instance"""
    global _cloudinary_service
    if _cloudinary_service is None:
        _cloudinary_service = CloudinaryService()
    return _cloudinary_service
