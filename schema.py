from pydantic import BaseModel
from typing import Optional


class MaterialProperty(BaseModel):
    name: str
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    unit: Optional[str] = None


class ResearchRequirements(BaseModel):
    required_elements: list[str]
    excluded_elements: list[str]
    properties: list[MaterialProperty]


  