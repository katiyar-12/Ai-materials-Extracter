def make_aflox_string(pydantic_output) : 

    # research_objective = pydantic_output.research_objective 
    required_els_list = pydantic_output.required_elements
    excluded_els_list = pydantic_output.excluded_elements 

 
    properties_list = pydantic_output.properties 
    
    query_parts = []

    if required_els_list :     
        required_elements_string =   "Species(" + ",".join(required_els_list) + ")" 
        query_parts.append(required_elements_string)

    if excluded_els_list :
        excluded_els_list = [("!" + el) for el in excluded_els_list]
        excluded_elements_string =   "Species(" + ",".join(excluded_els_list) + ")"
        query_parts.append(excluded_elements_string)

    PROPERTY_MAPPING = {
        # Electronic properties
        "band_gap": "Egap",
    
        # Physical properties
        "density": "density",
        "volume": "volume_cell",
    
        # Thermodynamic properties
        "formation_energy": "enthalpy_formation_atom",
    
        # Structural properties
        "crystal_structure": "Pearson_symbol_relax",
        "space_group": "spacegroup_relax",
        }
    
    for property in properties_list : 
            key_name = property.name

            w = PROPERTY_MAPPING.get(key_name)

            if w is None:
                continue
            
            s = ""
            if property.minimum is not None and property.maximum is not None:
                s = f"{w}({property.minimum}*,*{property.maximum})"
            elif property.maximum is not None : 
                s = f"{w}(*{property.maximum})" 
            elif property.minimum is not None : 
                s = f"{w}(*{property.minimum})"
            elif property.target is not None : 
                tolerance = 0.1
                minimum = property.target - tolerance
                maximum = property.target + tolerance
                s = f"{w}({minimum}*,*{maximum})"
    
            query_parts.append(s)

    query_parts.append("format(json)")
    query_parts.append("paging(1,20)")

    final_query = ",".join(query_parts)

    return final_query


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

# from .pydantic_first_node import ResearchRequirements , MaterialProperty
requirements = ResearchRequirements(
    properties=[
        MaterialProperty(
            name="Band Gap",
            minimum=1.3,
            maximum=1.6,
            unit="eV"
        ),
        MaterialProperty(
            name="Optical Absorption Coefficient",
            minimum=100000.0,
            unit="cm^-1"
        ),
        MaterialProperty(
            name="Thermal Stability Temperature",
            minimum=600.0,
            unit="K"
        ),
        MaterialProperty(
            name="Defect Density",
            maximum=1e15,
            unit="cm^-3"
        ),
        MaterialProperty(
            name="Formation Energy",
            maximum=0.0,
            unit="eV/atom"
        ),
        MaterialProperty(
            name="Hull Distance",
            maximum=0.0,
            unit="eV/atom"
        )
    ],
    required_elements=[
        "Si", "Ge", "Sn", "S",
        "Se", "Zn", "Cu", "Al"
    ],
    excluded_elements=["Pb"],
    is_complete=True
)
print(make_aflox_string(requirements))