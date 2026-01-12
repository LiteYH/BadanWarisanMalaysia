"""
Pydantic schemas for video memento generation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from enum import Enum


class VideoStyle(str, Enum):
    """Video generation style presets"""
    CINEMATIC = "cinematic"
    VIBRANT = "vibrant"
    NOSTALGIC = "nostalgic"
    MODERN = "modern"


class SafetyStatus(str, Enum):
    """Content safety check status"""
    SAFE = "safe"
    UNSAFE = "unsafe"
    REVIEW_NEEDED = "review_needed"


class VideoGenerationRequest(BaseModel):
    """Request schema for video generation"""
    prompt: str = Field(..., min_length=5, max_length=500, description="User prompt for video generation")
    duration: int = Field(10, ge=10, le=20, description="Video duration in seconds")
    style: Optional[VideoStyle] = Field(VideoStyle.CINEMATIC, description="Video style preset")
    
    @field_validator('prompt')
    @classmethod
    def validate_prompt(cls, v: str) -> str:
        """Basic prompt validation"""
        if not v.strip():
            raise ValueError("Prompt cannot be empty")
        return v.strip()


class SafetyCheckResult(BaseModel):
    """Result of content safety validation"""
    is_safe: bool
    status: SafetyStatus
    reason: Optional[str] = None
    blocked_categories: List[str] = []


class PromptSuggestion(BaseModel):
    """Malaysian cultural prompt suggestion"""
    id: str
    category: str
    emoji: str
    text: str
    description: Optional[str] = None


class VideoGenerationResponse(BaseModel):
    """Response schema for video generation"""
    video_url: Optional[str] = None
    status: str
    message: str
    description: Optional[str] = None  # AI-generated description of the video
    generation_time: Optional[float] = None
    prompt_used: Optional[str] = None


class PromptSuggestionsResponse(BaseModel):
    """Response schema for prompt suggestions"""
    suggestions: List[PromptSuggestion]
    total: int
