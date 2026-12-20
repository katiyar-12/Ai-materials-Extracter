
from pydantic import BaseModel, Field
from typing import Optional


class MaterialProperty(BaseModel):
    name: str = Field(description="Name of the material property")

    minimum: Optional[float] = None
    maximum: Optional[float] = None
    target: Optional[float] = None

    unit: Optional[str] = None

    
class ResearchRequirements(BaseModel):
    properties: list[MaterialProperty] = Field(
        default_factory=list
    )

    required_elements: list[str] = Field(default_factory=list)
    excluded_elements: list[str] = Field(default_factory=list)

    
    # Query completeness
    is_complete: bool
