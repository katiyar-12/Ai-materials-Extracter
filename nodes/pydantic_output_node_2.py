from .model_and_pipeline import StatePipeline , model

def structured_output_node(state : StatePipeline ) :
    """generates out put in form of pydantic schema"""
    
    prompt = f"""
        You are a structured data extraction assistant for a materials discovery system using the Materials Project API.

    Your task is to convert the researcher's natural-language requirements into structured data following the provided Pydantic schema.

    ### 1. Element Extraction

    - Extract all explicitly required chemical elements.
    - Extract all explicitly excluded chemical elements.
    - Convert element names into standard chemical symbols (Iron → Fe, Oxygen → O).
    - Do not confuse required and excluded elements.
    - If no elements are mentioned, return an empty list.
    - Never invent elements.

    ### 2. Property Extraction

    Extract every explicitly mentioned material property as a separate MaterialProperty object.

    Use only the following property names:

    band_gap, chemsys, crystal_system, density, deprecated, e_electronic, e_ionic, e_total, efermi, elastic_anisotropy, elements, energy_above_hull, equilibrium_reaction_energy, exclude_elements, formation_energy, formula, g_reuss, g_voigt, g_vrh, has_props, has_reconstructed, is_gap_direct, is_metal, is_stable, k_reuss, k_voigt, k_vrh, magnetic_ordering, material_ids, n, num_elements, num_magnetic_sites, num_sites, num_unique_magnetic_sites, piezoelectric_modulus, poisson_ratio, possible_species, shape_factor, spacegroup_number, spacegroup_symbol, surface_energy_anisotropy, theoretical, total_energy, total_magnetization, total_magnetization_normalized_formula_units, total_magnetization_normalized_vol, uncorrected_energy, volume, weighted_surface_energy, weighted_work_function.

    Do not use property names outside this list.

    ### 3. Numerical Properties

    For numerical properties:

    - If a range is provided, extract its minimum and maximum.
    - If an exact value is provided, set minimum and maximum to the same value.
    - If only a minimum is provided, populate minimum and leave maximum null.
    - If only a maximum is provided, populate maximum and leave minimum null.
    - If no numerical constraint is provided, leave both fields null.
    - Preserve negative values and decimal precision.
    - Extract units when explicitly mentioned or confidently inferable.
    - Never invent numerical values or missing boundaries.

    ### 4. Boolean and Categorical Properties

    For Boolean and categorical properties:

    - Store the requested value in the `value` field.
    - Leave minimum and maximum null.
    - Use Boolean values for Boolean properties.
    - Use strings for categorical properties.

    Examples:

    - Stable materials → name: is_stable, value: true
    - Metallic materials → name: is_metal, value: true
    - Direct band gap → name: is_gap_direct, value: true
    - Cubic materials → name: crystal_system, value: cubic
    - Ferromagnetic materials → name: magnetic_ordering, value: FM

    ### 5. Generic Queries

    If the researcher provides a generic query without meaningful selection criteria:

    - Generate a small number of relevant material properties.
    - Prefer common properties such as band_gap, density, formation_energy, and energy_above_hull where appropriate.
    - Keep generated filters broad and scientifically reasonable.
    - Do not invent elements or numerical boundaries.
    - Do not add generic properties when meaningful filters are already provided.

    ### 6. Output Requirements

    - Follow the Pydantic schema exactly.
    - Always return lists, including empty lists.
    - Use null for unspecified optional fields.
    - Do not add extra fields.
    - Do not provide explanations or reasoning.
    - Return only structured data compatible with the Pydantic schema.

    ### Input Research Requirements

    {state["extracted_text"]}
    """

    model_with_str_output = model.with_structured_output(ResearchRequirements , method="json_schema") 

    try:
        response = model_with_str_output.invoke(prompt) 
        print("second node gives response")
        print("\n")
        print("\n")
        print("\n")
        print(response)
        print("\n")
        print("\n")
    except Exception as e:
        print("second node failed")
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"structured_output" : response} 


from pydantic import BaseModel, Field, StrictBool
from typing import Optional, Union


class MaterialProperty(BaseModel):
    name: str
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    value: Optional[Union[StrictBool, str]] = None
    unit: Optional[str] = None


class ResearchRequirements(BaseModel):
    required_elements: list[str] = Field(default_factory=list)
    excluded_elements: list[str] = Field(default_factory=list)
    properties: list[MaterialProperty] = Field(default_factory=list)