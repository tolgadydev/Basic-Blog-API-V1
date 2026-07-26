# PYDANTİC MODELLERİ



from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class PostBase(BaseModel):
    """Temel post alanları"""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    published: bool = True
    
    class Config:
        schema_extra = {
            "example": {
                "title": "FastAPI ile Blog API Geliştirme",
                "content": "Bu yazıda FastAPI kullanarak nasıl blog API geliştirebileceğinizi öğreneceksiniz...",
                "published": True
            }
        }

class PostCreate(PostBase):
    """Post oluşturma için"""
    pass

class PostUpdate(BaseModel):
    """Post güncelleme için (tüm alanlar opsiyonel)"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    published: Optional[bool] = None

class PostResponse(PostBase):
    """API response için"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True
