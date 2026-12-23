from langchain.chat_models import init_chat_model 
from typing import TypedDict 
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



class StatePipeline(TypedDict) : 

    raw_input : str 
    extracted_text : str
    structured_output  : ResearchRequirements
    extract_materials : list 
    top_materials : list


model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )
