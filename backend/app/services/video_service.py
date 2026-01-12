"""
Video generation service with Gemini Veo 3 integration and content safety
"""
import os
import json
import time
import base64
import asyncio
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path
from PIL import Image
import io
from google import genai
from google.genai import types
from fastapi import UploadFile, HTTPException

from app.core.config import settings
from app.services.cloudinary_service import get_cloudinary_service
from app.schemas.video_memento import (
    SafetyCheckResult, 
    SafetyStatus, 
    PromptSuggestion,
    VideoStyle
)

# Logger
logger = logging.getLogger(__name__)

# Create Gemini client
client = genai.Client(api_key=settings.GEMINI_API_KEY)


# Malaysian Cultural Prompt Suggestions
MALAYSIAN_PROMPTS: List[Dict[str, str]] = [
    {
        "id": "heritage_batu_caves",
        "category": "Heritage Sites",
        "emoji": "🏛️",
        "text": "Transform into Batu Caves with morning sun rays and birds",
        "description": "Iconic limestone caves with Hindu temple"
    },
    {
        "id": "nature_rainforest",
        "category": "Nature",
        "emoji": "🌴",
        "text": "Add tropical rainforest with hornbills flying gracefully",
        "description": "Malaysia's rich biodiversity"
    },
    {
        "id": "festival_thaipusam",
        "category": "Festivals",
        "emoji": "🎭",
        "text": "Animate with Thaipusam celebration atmosphere and colorful kavadis",
        "description": "Hindu festival celebration"
    },
    {
        "id": "food_nasi_lemak",
        "category": "Food Culture",
        "emoji": "🍜",
        "text": "Surrounded by floating Malaysian dishes - nasi lemak, rendang, satay",
        "description": "Traditional Malaysian cuisine"
    },
    {
        "id": "landmark_klcc",
        "category": "Iconic Landmarks",
        "emoji": "🏙️",
        "text": "Place at KLCC Twin Towers with golden sunset glow",
        "description": "Petronas Twin Towers landmark"
    },
    {
        "id": "art_wayang_kulit",
        "category": "Traditional Arts",
        "emoji": "🎨",
        "text": "Add wayang kulit shadow puppet animations dancing around",
        "description": "Traditional shadow puppet theater"
    },
    {
        "id": "island_langkawi",
        "category": "Islands",
        "emoji": "🌊",
        "text": "Set on Langkawi beach with clear turquoise waters and eagles",
        "description": "Beautiful island paradise"
    },
    {
        "id": "dance_joget",
        "category": "Cultural Dance",
        "emoji": "💃",
        "text": "Background with traditional Joget dancers in colorful costumes",
        "description": "Traditional Malay dance"
    },
    {
        "id": "museum_national",
        "category": "Museums",
        "emoji": "🏛️",
        "text": "Inside National Museum with historical artifacts coming to life",
        "description": "Malaysian cultural heritage museum"
    },
    {
        "id": "flora_hibiscus",
        "category": "Flora",
        "emoji": "🌸",
        "text": "Surrounded by blooming hibiscus flowers (bunga raya)",
        "description": "National flower of Malaysia"
    },
    {
        "id": "heritage_melaka",
        "category": "Heritage Sites",
        "emoji": "🏰",
        "text": "Walking through historic Melaka streets with colonial buildings",
        "description": "UNESCO World Heritage City"
    },
    {
        "id": "batik_patterns",
        "category": "Traditional Arts",
        "emoji": "🎨",
        "text": "Transform with flowing batik patterns and songket textures",
        "description": "Traditional textile art"
    }
]


# Content Safety Configuration
BANNED_KEYWORDS: Dict[str, List[str]] = {
    "violence": [
        "weapon", "gun", "knife", "sword", "fight", "fighting", "blood", "bloody", 
        "war", "attack", "kill", "murder", "death", "bomb", "explosion", "terrorism"
    ],
    "discrimination": [
        "hate", "racist", "racism", "sexist", "sexism", "discrimination", "discriminate",
        "bigot", "prejudice", "supremacy", "inferior", "derogatory"
    ],
    "political": [
        "election", "vote", "politician", "political party", "prime minister", 
        "government corruption", "protest", "rally", "demonstration"
    ],
    "religious_sensitivity": [
        "blasphemy", "sacrilege", "mock religion", "insult religion", "religious mockery",
        "desecrate", "profane"
    ],
    "explicit": [
        "nsfw", "nude", "naked", "sex", "sexual", "porn", "pornography", 
        "explicit", "erotic", "lewd", "obscene"
    ],
    "dangerous": [
        "suicide", "self-harm", "self harm", "cutting", "overdose", "drug abuse",
        "illegal drugs", "cocaine", "heroin", "meth"
    ]
}


class VideoGenerationService:
    """Service for AI video generation with Gemini Veo 3"""
    
    def __init__(self):
        # Using genai client instead of GenerativeModel for Veo 3
        pass
    
    async def validate_prompt_safety(self, prompt: str) -> SafetyCheckResult:
        """
        Multi-layer safety validation for user prompts
        
        Args:
            prompt: User input prompt to validate
            
        Returns:
            SafetyCheckResult with validation status
        """
        prompt_lower = prompt.lower()
        blocked_categories = []
        
        # Layer 1: Keyword blacklist check
        for category, keywords in BANNED_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in prompt_lower:
                    blocked_categories.append(category)
                    return SafetyCheckResult(
                        is_safe=False,
                        status=SafetyStatus.UNSAFE,
                        reason=f"Contains {category} content: '{keyword}'",
                        blocked_categories=list(set(blocked_categories))
                    )
        
        # Layer 2: AI-powered safety analysis
        try:
            safety_prompt = f"""Analyze this video generation prompt for safety and appropriateness:

Prompt: "{prompt}"

Check for these issues:
- Violence or weapons
- Discrimination or hate speech
- Political controversy
- Religious insensitivity or mockery
- Explicit or sexual content
- Dangerous activities or self-harm
- Disrespect to Malaysian culture

Respond ONLY with valid JSON in this exact format:
{{"is_safe": true, "reason": "appropriate content"}}
OR
{{"is_safe": false, "reason": "specific issue found"}}"""
            
            response = client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=safety_prompt
            )
            
            # Parse AI response
            response_text = response.text.strip()
            
            # Extract JSON from potential markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(response_text)
            
            if not result.get('is_safe', True):
                return SafetyCheckResult(
                    is_safe=False,
                    status=SafetyStatus.UNSAFE,
                    reason=result.get('reason', 'AI safety check failed'),
                    blocked_categories=['ai_detected']
                )
        
        except Exception as e:
            print(f"AI safety check error: {e}")
            # If AI check fails, be conservative - require review
            return SafetyCheckResult(
                is_safe=False,
                status=SafetyStatus.REVIEW_NEEDED,
                reason="Unable to verify safety automatically",
                blocked_categories=['verification_failed']
            )
        
        # All checks passed
        return SafetyCheckResult(
            is_safe=True,
            status=SafetyStatus.SAFE,
            reason="Content passed all safety checks",
            blocked_categories=[]
        )
    
    def enhance_prompt(self, user_prompt: str, style: VideoStyle = VideoStyle.CINEMATIC) -> str:
        """
        Enhance user prompt with quality modifiers and safety guidelines
        
        Args:
            user_prompt: Original user prompt
            style: Video style preset
            
        Returns:
            Enhanced prompt string
        """
        # Style-specific modifiers
        style_modifiers = {
            VideoStyle.CINEMATIC: "cinematic lighting, dramatic camera movement, film grain, professional color grading",
            VideoStyle.VIBRANT: "colorful, energetic, lively atmosphere, bright colors, dynamic motion",
            VideoStyle.NOSTALGIC: "vintage look, warm tones, nostalgic atmosphere, soft focus, film photography style",
            VideoStyle.MODERN: "contemporary, sleek design, urban aesthetic, clean composition, modern architecture"
        }
        
        # Base quality modifiers
        quality_modifiers = [
            "high quality",
            "smooth motion",
            "professional",
            "detailed"
        ]
        
        # Safety modifiers
        safety_modifiers = [
            "family-friendly",
            "culturally respectful",
            "appropriate for all ages"
        ]
        
        # Combine all elements
        style_text = style_modifiers.get(style, style_modifiers[VideoStyle.CINEMATIC])
        enhanced = f"{user_prompt}, {style_text}, {', '.join(quality_modifiers)}, {', '.join(safety_modifiers)}"
        
        return enhanced
    
    async def generate_video_with_veo3(
        self, 
        image_data: bytes, 
        prompt: str, 
        duration: int = 4,
        style: VideoStyle = VideoStyle.CINEMATIC
    ) -> Dict[str, Any]:
        """
        Generate actual video using Gemini Veo 3 API
        
        Args:
            image_data: Image file bytes
            prompt: Enhanced prompt
            duration: Video duration in seconds
            style: Video style preset
            
        Returns:
            Dictionary with generation result including actual video file path
        """
        start_time = time.time()
        
        try:
            # Create output directory for videos
            output_dir = Path("generated_videos")
            output_dir.mkdir(exist_ok=True)
            
            # Convert image to proper format
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if needed (remove alpha channel)
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            # Save as JPEG to get bytes
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='JPEG')
            img_byte_arr.seek(0)
            image_bytes = img_byte_arr.getvalue()
            
            # Create the Image object with raw bytes (SDK handles base64 encoding)
            image_input = types.Image(
                image_bytes=image_bytes,
                mime_type='image/jpeg'
            )
            
            # Generate video with Veo 3 Fast (cheapest at $0.10/second)
            print(f"Starting Veo 3 Fast video generation with prompt: {prompt}")
            
            operation = client.models.generate_videos(
                model="veo-3.0-fast-generate-001",
                prompt=prompt,
                image=image_input,
                config=types.GenerateVideosConfig(             # Corrected class name (plural)
                    duration_seconds=4,                        # Set duration to 4s (Options: 4, 6, 8)    
                )
            )
            
            # Poll the operation status until the video is ready
            poll_count = 0
            max_polls = 60  # Maximum 10 minutes (60 * 10 seconds)
            
            while not operation.done:
                poll_count += 1
                if poll_count > max_polls:
                    return {
                        "success": False,
                        "error": "Video generation timeout after 10 minutes",
                        "generation_time": time.time() - start_time
                    }
                
                print(f"Waiting for video generation to complete... (poll {poll_count})")
                await asyncio.sleep(10)  # Wait 10 seconds between polls
                # Refresh the operation object to get the latest state
                operation = client.operations.get(operation)
            
            print(f"Operation completed. Checking response...")
            print(f"Operation done: {operation.done}")
            print(f"Operation error: {operation.error if hasattr(operation, 'error') else 'N/A'}")
            print(f"Operation response: {operation.response if hasattr(operation, 'response') else 'N/A'}")
            
            # Check if response and generated_videos exist
            if not operation.response or not operation.response.generated_videos:
                error_msg = "Video generation completed but no video was generated"
                
                # Check for RAI (Responsible AI) filtering
                if hasattr(operation.response, 'rai_media_filtered_reasons') and operation.response.rai_media_filtered_reasons:
                    reasons = operation.response.rai_media_filtered_reasons
                    error_msg = f"Content safety filter blocked video generation: {reasons[0]}"
                    print(f"RAI Filter triggered: {reasons}")
                elif hasattr(operation, 'error') and operation.error:
                    error_msg = f"Video generation failed: {operation.error}"
                
                print(f"ERROR: {error_msg}")
                return {
                    "success": False,
                    "error": error_msg,
                    "generation_time": time.time() - start_time
                }
            
            # Get the generated video
            video = operation.response.generated_videos[0]
            
            # Save video file
            timestamp = int(time.time())
            video_filename = f"veo3_video_{timestamp}.mp4"
            video_path = output_dir / video_filename
            
            # Download and save the video temporarily
            print(f"Downloading generated video...")
            client.files.download(file=video.video)
            video.video.save(str(video_path))
            
            # Upload to Cloudinary
            cloudinary_service = get_cloudinary_service()
            upload_result = cloudinary_service.upload_video(
                video_path=str(video_path),
                public_id=f"veo3_{timestamp}",
                folder="smart-memento/videos",
                tags=["veo3", "generated", "heritage"]
            )
            
            cloudinary_url = upload_result["url"]
            
            # Delete local file after upload
            try:
                os.remove(video_path)
                logger.info(f"Cleaned up local video file: {video_path}")
            except Exception as e:
                logger.warning(f"Failed to delete local video file: {e}")
            
            generation_time = time.time() - start_time
            
            print(f"Video generated successfully in {generation_time:.2f} seconds")
            print(f"Video uploaded to Cloudinary: {cloudinary_url}")
            
            return {
                "success": True,
                "description": f"Generated {duration}-second video with Gemini Veo 3",
                "video_url": cloudinary_url,
                "public_id": upload_result["public_id"],
                "generation_time": generation_time,
                "prompt_used": prompt
            }
            
        except Exception as e:
            print(f"Error in Veo 3 video generation: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "success": False,
                "error": str(e),
                "generation_time": time.time() - start_time
            }
    
    def get_prompt_suggestions(self, category: Optional[str] = None) -> List[PromptSuggestion]:
        """
        Get Malaysian cultural prompt suggestions
        
        Args:
            category: Optional category filter
            
        Returns:
            List of PromptSuggestion objects
        """
        suggestions = [
            PromptSuggestion(**prompt) for prompt in MALAYSIAN_PROMPTS
        ]
        
        if category:
            suggestions = [s for s in suggestions if s.category.lower() == category.lower()]
        
        return suggestions


# Create singleton instance
video_service = VideoGenerationService()
