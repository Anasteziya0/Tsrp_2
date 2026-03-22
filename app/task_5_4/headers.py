"""
Модели для обработки заголовков (Задание 5.4)
"""
from pydantic import BaseModel, field_validator
from fastapi import Header
import re


class CommonHeaders(BaseModel):
    user_agent: str = Header(..., alias="User-Agent")
    accept_language: str = Header(..., alias="Accept-Language")
    
    @field_validator('accept_language')
    @classmethod
    def validate_accept_language(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Accept-Language header is required')
        
        parts = [p.strip() for p in v.split(',')]
        
        for part in parts:
            if ';q=' in part:
                lang_part, q_part = part.split(';q=', 1)
                if not re.match(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?$', lang_part):
                    raise ValueError(f'Invalid language format: {lang_part}')
                try:
                    q_value = float(q_part)
                    if not 0 <= q_value <= 1:
                        raise ValueError(f'Quality value must be between 0 and 1')
                except ValueError:
                    raise ValueError(f'Invalid quality value')
            else:
                if not re.match(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?$', part):
                    raise ValueError(f'Invalid language format: {part}')
        
        return v