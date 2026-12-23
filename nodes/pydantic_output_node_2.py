from .model_and_pipeline import StatePipeline , model

def structured_output_node(state : StatePipeline ) :
    """generates out put in form of pydantic schema"""

    prompt = f"""
        You are a structured data extraction assistant for a materials discovery system.

    Your task is to convert the given research requirements text into structured data following the provided Pydantic schema.

    ### Extraction Instructions

    1. Extract all required chemical elements and represent them using standard chemical symbols.
    2. Extract all excluded chemical elements and represent them using standard chemical symbols.
    3. Extract every material property mentioned in the text as a separate property object.
    4. For each property:
    - Extract its standardized property name.
    - Extract its minimum value, if specified.
    - Extract its maximum value, if specified.
    - Extract its associated unit, if specified.
    5. If a minimum or maximum is not specified, return null for that field.
    6. If a unit is not specified and cannot be confidently inferred, return null.
    7. Never assume an unspecified minimum or maximum is zero.
    8. Do not invent properties, elements, numerical values or units.
    9. Preserve the original numerical values and their intended meaning.
    10. If no required or excluded elements are mentioned, return an empty list for the corresponding field.
    11. If no properties are mentioned, return an empty properties list.
    12. Do not combine multiple properties into one object.

    ### Property Naming

    Use consistent property names wherever possible:
    - Band gap → band_gap
    - Density → density
    - Formation energy → formation_energy
    - Volume → volume
    - Crystal structure → crystal_structure
    - Space group → space_group

    ### Output Rules

    - Follow the provided Pydantic schema exactly.
    - Every list field must contain a list, even if empty.
    - Minimum and maximum must be numerical values or null.
    - Never return numerical values as strings.
    - Do not include explanations or additional text outside the structured output.

    ### Input Research Requirements

    {state["extracted_text"]}
    """

    model_with_str_output = model.with_structured_output(ResearchRequirements , method="json_schema") 

    try:
        response = model_with_str_output.invoke(prompt) 
    except Exception as e:
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"structured_output" : response} 




from pydantic import BaseModel
from typing import Optional, Union


class MaterialProperty(BaseModel):
    name: str
    value: Optional[Union[float, bool, str]] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    unit: Optional[str] = None


class ResearchRequirements(BaseModel):
    required_elements: list[str] = []
    excluded_elements: list[str] = []
    properties: list[MaterialProperty] = []