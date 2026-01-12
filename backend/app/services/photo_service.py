"""
Photo enhancement service using Google Gemini API for heritage-style image enhancement
"""
import google.generativeai as genai
from PIL import Image
import io
import os
import logging
from pathlib import Path
from typing import Tuple, Optional
import uuid

from app.core.config import settings
from app.services.cloudinary_service import get_cloudinary_service

logger = logging.getLogger(__name__)


class PhotoEnhancementService:
    """Service for enhancing photos with Malaysian heritage styles"""
    
    # Heritage style prompts optimized for Gemini image-to-image generation
    STYLE_PROMPTS = {
        "chinese": {
            "name": "Chinese Heritage (Peranakan)",
            "description": "Traditional Malaysian-Chinese heritage with Peranakan elements",
            "colors": ["red", "gold", "turquoise"],
            "patterns": ["Peranakan tiles", "floral motifs", "Chinese lanterns"],
            "mood": "warm, festive, elegant",
            "prompt": """Enhance the uploaded photo with traditional Malaysian-Chinese heritage style. Preserve the heritage building and visitor's face exactly. Add subtle Peranakan patterns, intricate Chinese lantern motifs, red and gold decorative accents, and delicate floral designs. Maintain realistic lighting, soft natural shadows, and cultural elegance, creating a memorable souvenir photo while keeping the original number of people intact."""
        },
        "malay": {
            "name": "Malay Heritage (Batik & Songket)",
            "description": "Traditional Malay heritage with batik and kampung elements",
            "colors": ["gold", "brown", "blue", "green"],
            "patterns": ["batik", "songket", "floral", "geometric"],
            "mood": "warm, cultural, elegant",
            "prompt": """Enhance the uploaded photo with traditional Malay heritage style. Preserve the heritage building and visitor's face. Apply subtle batik patterns, songket textures, wooden carvings, and decorative Malay motifs in earthy and vibrant tones. Keep realistic shadows, lighting, and cultural authenticity. Ensure no additional people appear and the original composition remains unchanged, creating a keepsake photo with Malay heritage charm."""
        },
        "indian": {
            "name": "Indian Heritage (Temple & Textile)",
            "description": "Traditional Indian-Malaysian heritage with temple and textile elements",
            "colors": ["bright red", "orange", "gold", "turquoise", "deep blue"],
            "patterns": ["mandala", "paisley", "textile motifs"],
            "mood": "vibrant, festive, elegant",
            "prompt": """Enhance the uploaded photo with traditional Indian-Malaysian heritage style. Preserve the heritage building and visitor's face. Integrate ornate Indian textile patterns, vibrant sari-inspired colors, intricate floral and mandala motifs, and temple architectural accents. Maintain realistic lighting, soft shadows, and rich cultural textures, creating a visually striking souvenir while keeping the original number of people intact."""
        }
    }
    
    def __init__(self):
        """Initialize the photo enhancement service"""
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set in environment variables")
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)
        
        # Initialize the model - Use gemini-2.5-flash-image for image-to-image generation
        self.model = genai.GenerativeModel('gemini-2.5-flash-image')
        
        logger.info("Photo Enhancement Service initialized with Gemini 2.5 Flash Image")
    
    def get_style_info(self, style: str) -> dict:
        """Get information about a specific heritage style"""
        if style not in self.STYLE_PROMPTS:
            raise ValueError(f"Invalid style: {style}. Choose from: {list(self.STYLE_PROMPTS.keys())}")
        
        style_data = self.STYLE_PROMPTS[style]
        return {
            "style": style,
            "name": style_data["name"],
            "description": style_data["description"],
            "colors": style_data["colors"],
            "patterns": style_data["patterns"],
            "mood": style_data["mood"]
        }
    
    def get_all_styles(self) -> list[dict]:
        """Get information about all available heritage styles"""
        return [self.get_style_info(style) for style in self.STYLE_PROMPTS.keys()]
    
    async def enhance_photo(self, image_bytes: bytes, style: str) -> Tuple[bytes, str, str]:
        """
        Enhance a photo with the specified Malaysian heritage style using Gemini 2.5 Flash Image
        and upload to Cloudinary
        
        Args:
            image_bytes: The original photo as bytes
            style: The heritage style to apply ('chinese', 'malay', or 'indian')
        
        Returns:
            Tuple of (enhanced_image_bytes, style_name, cloudinary_url)
        """
        if style not in self.STYLE_PROMPTS:
            raise ValueError(f"Invalid style: {style}. Choose from: {list(self.STYLE_PROMPTS.keys())}")
        
        try:
            # Load the image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Get the style prompt
            style_data = self.STYLE_PROMPTS[style]
            prompt = style_data["prompt"]
            
            logger.info(f"Enhancing photo with {style_data['name']} style using Gemini 2.5 Flash Image")
            
            # Generate enhanced image using Gemini 2.5 Flash Image (image-to-image generation)
            # Pass the prompt and image to generate_content
            response = self.model.generate_content([
                prompt,
                image
            ])
            
            # Extract the generated image from response
            # Gemini 2.5 Flash Image returns the enhanced image in response.parts
            enhanced_image_data = None
            
            logger.info(f"Response parts count: {len(response.parts)}")
            
            for idx, part in enumerate(response.parts):
                logger.info(f"Part {idx}: type={type(part)}, has inline_data={hasattr(part, 'inline_data')}")
                
                # Check if part has inline_data attribute
                if hasattr(part, 'inline_data') and part.inline_data is not None:
                    inline_data = part.inline_data
                    
                    # Check if inline_data has mime_type indicating it's an image
                    if hasattr(inline_data, 'mime_type'):
                        logger.info(f"  mime_type: {inline_data.mime_type}")
                        if inline_data.mime_type and inline_data.mime_type.startswith('image/'):
                            # Get the data attribute
                            if hasattr(inline_data, 'data'):
                                enhanced_image_data = inline_data.data
                                logger.info(f"  Found image data: type={type(enhanced_image_data)}, size={len(enhanced_image_data) if isinstance(enhanced_image_data, (bytes, str)) else 'unknown'}")
                                break
                
                # Check for text parts to log what the model says
                if hasattr(part, 'text') and part.text:
                    logger.info(f"  Text part: {part.text[:100]}...")
            
            if enhanced_image_data is None:
                logger.error("No image data found in response")
                logger.error(f"Response candidate count: {len(response.candidates)}")
                if hasattr(response, 'prompt_feedback'):
                    logger.error(f"Prompt feedback: {response.prompt_feedback}")
                raise Exception("No enhanced image returned from Gemini API. The model may not have generated an image.")
            
            # Convert the image data to PIL Image
            import base64
            
            # Handle base64 string
            if isinstance(enhanced_image_data, str):
                logger.info("Decoding base64 string to bytes")
                image_bytes_decoded = base64.b64decode(enhanced_image_data)
            elif isinstance(enhanced_image_data, bytes):
                logger.info("Using bytes directly")
                image_bytes_decoded = enhanced_image_data
            else:
                raise Exception(f"Unexpected image data type: {type(enhanced_image_data)}")
            
            # Open as PIL Image
            enhanced_image = Image.open(io.BytesIO(image_bytes_decoded))
            logger.info(f"Successfully loaded enhanced image: {enhanced_image.size} {enhanced_image.mode}")
            
            # Convert PIL Image to bytes (JPEG format)
            output_buffer = io.BytesIO()
            enhanced_image.save(output_buffer, format='JPEG', quality=95)
            enhanced_bytes = output_buffer.getvalue()
            
            # Upload to Cloudinary
            cloudinary_service = get_cloudinary_service()
            unique_id = f"{style}_{uuid.uuid4().hex[:8]}"
            
            upload_result = cloudinary_service.upload_image(
                image_bytes=enhanced_bytes,
                public_id=unique_id,
                folder="smart-memento/photos",
                tags=["enhanced", style, "heritage"]
            )
            
            cloudinary_url = upload_result["url"]
            
            logger.info(f"Successfully enhanced photo with {style_data['name']} style")
            logger.info(f"Uploaded to Cloudinary: {cloudinary_url}")
            return enhanced_bytes, style_data["name"], cloudinary_url
            
        except Exception as e:
            logger.error(f"Error enhancing photo: {str(e)}", exc_info=True)
            raise Exception(f"Failed to enhance photo: {str(e)}")
    
    def delete_photo(self, public_id: str) -> bool:
        """
        Delete a photo from Cloudinary
        
        Args:
            public_id: The Cloudinary public ID of the photo to delete
        
        Returns:
            True if deletion was successful
        """
        try:
            cloudinary_service = get_cloudinary_service()
            success = cloudinary_service.delete_resource(public_id, resource_type="image")
            
            if success:
                logger.info(f"Photo deleted from Cloudinary: {public_id}")
            else:
                logger.warning(f"Failed to delete photo from Cloudinary: {public_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error deleting photo: {str(e)}")
            return False
    
    # Note: save_enhanced_photo method is deprecated - Cloudinary handles storage now
    # Kept for backwards compatibility if needed


# Global service instance
_photo_service = None

def get_photo_service() -> PhotoEnhancementService:
    """Get or create the photo enhancement service instance"""
    global _photo_service
    if _photo_service is None:
        _photo_service = PhotoEnhancementService()
    return _photo_service
