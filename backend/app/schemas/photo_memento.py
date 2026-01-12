"""
Schemas for photo memento API
"""
from pydantic import BaseModel, Field
from enum import Enum


class HeritageStyle(str, Enum):
    """Available Malaysian heritage styles"""
    CHINESE = "chinese"
    MALAY = "malay"
    INDIAN = "indian"


class PhotoEnhanceRequest(BaseModel):
    """Request model for photo enhancement"""
    style: HeritageStyle = Field(..., description="Heritage style to apply")
    
    class Config:
        use_enum_values = True


class PhotoEnhanceResponse(BaseModel):
    """Response model for photo enhancement"""
    success: bool
    message: str
    style: str
    output_filename: str | None = None
    
    class Config:
        from_attributes = True


class StyleInfoResponse(BaseModel):
    """Response model for style information"""
    style: str
    name: str
    description: str
    colors: list[str]
    patterns: list[str]
    mood: str
