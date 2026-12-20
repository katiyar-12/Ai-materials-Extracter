
from langgraph.graph import StateGraph , START , END 
from dotenv import load_dotenv 
from langchain.chat_models import init_chat_model 
import requests 
from mp_api.client import MPRester
from typing import TypedDict
import os
from schema import ResearchRequirements 


model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )


class StatePipeline(TypedDict) : 
    raw_input : str 
    extracted_text : str
    structured_output  : ResearchRequirements
    extract_materials : list 
    top_materials : list



def extract_node(state : StatePipeline) : 

    """extract info from query"""

    prompt = f"""
        Extract structured materials-screening constraints from the text below. Return ONLY a Markdown table with the columns `Information` and `Extracted result`.

        Rules:
        - Use ONLY facts explicitly stated in the text. Do NOT infer, assume, or fill in missing bounds.
        - Normalize chemical symbols (e.g., Si, Pb, Hg) and keep units with numeric values (e.g., eV, g/cm³).
        - If a property has multiple bounds (e.g., minimum and maximum), output separate rows matching the format below.
        - If a field is absent or not specified in the text, write `Not specified`.
        - If the text mentions multiple candidate materials or conflicting constraints, separate them with a clear subheading or note the conflict rather than merging them.

        Expected row format:
        | Information | Extracted result |
        | --- | --- |
        | Required elements | ... |
        | Excluded elements | ... |
        | Property | ... |
        | Minimum | ... |
        | Maximum | ... |

        Text: {state["raw_input"]}
    """
    response = model.invoke(prompt)
    print("===================================generating strunctured text info=================================================================================")
    print(response.content)
    return {"extracted_text" : response.content }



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

    response = model_with_str_output.invoke(prompt) 
    print("===================================generating strunctured pydantic output=================================================================================")
    print(response)
    return {"structured_output" : response} 

def create_params(obj) : 
    print(obj)

    search_params = {
        "elements" : obj.required_elements , 
        "exclude_elements" : obj.excluded_elements, 

        "fields" : [
        "material_id",
        "formula_pretty",
        "band_gap",
        "density",
        "formation_energy_per_atom",
        "volume",
        "structure"
    ]
    }

    PROPERTY_MAPPING = {
        "band_gap": "band_gap",
        "density": "density",
        "formation_energy": "formation_energy_per_atom",
        "volume": "volume"
    }

    props = obj.properties 
    unsupported_properties = []

    for prop in props:

        name = prop.name
        minimum = prop.minimum
        maximum = prop.maximum

        if name not in PROPERTY_MAPPING:
            unsupported_properties.append(name)
            continue
        if minimum is None and maximum is None:
            raise ValueError(f"No range specified for {name}")
        
        if minimum is None and maximum is None:
            continue

        api_name = PROPERTY_MAPPING[name]

        search_params[api_name] = (minimum, maximum)

    if unsupported_properties:
        raise ValueError(
            f"Unsupported properties: {unsupported_properties}"
        )

    return search_params

def material_extract_node(state : StatePipeline) :

    """extract materials from matrials dataset with the help of material dataset api"""

    obj = state["structured_output"] 

    print(obj)
    search_params = create_params(obj)
        
    with MPRester(os.getenv("MATERIAL_DATASET_API")) as mpr:

        results = mpr.materials.summary.search(
            **search_params
        )

    results_data = []

    for material in results:

        data = {
            "material_id": str(material.material_id),
            "formula": material.formula_pretty,
            "band_gap": material.band_gap,
            "density": material.density,
            "formation_energy_per_atom": material.formation_energy_per_atom,
            "volume": material.volume
        }

        results_data.append(data)

    print("===================================generating all materials list=================================================================================")

    print(results_data)
  
    return {"extract_materials" : results_data}






def rank_materials(materials, requirements, top_n=10):
    ranked = []

    for material in materials:

        total_score = 0
        valid_properties = 0
        invalid_material = False

        for prop in requirements.properties:

            name = prop.name
            minimum = prop.minimum
            maximum = prop.maximum

            value = material.get(name)

            # Skip material if requested property is missing
            if value is None:
                invalid_material = True
                break

            # Both minimum and maximum are specified
            if minimum is not None and maximum is not None:

                if minimum > maximum:
                    raise ValueError(
                        f"Minimum cannot exceed maximum for {name}"
                    )

                midpoint = (minimum + maximum) / 2
                distance = abs(value - midpoint)

                score = distance / (maximum - minimum)

            # Only minimum is specified
            elif minimum is not None:

                if value < minimum:
                    score = (minimum - value) / max(abs(minimum), 1)

                else:
                    score = 0

            # Only maximum is specified
            elif maximum is not None:

                if value > maximum:
                    score = (value - maximum) / max(abs(maximum), 1)

                else:
                    score = 0

            else:
                continue

            total_score += score
            valid_properties += 1

        if invalid_material or valid_properties == 0:
            continue

        average_score = total_score / valid_properties

        ranked.append((average_score, material))

    # Lowest score = closest match
    ranked.sort(key=lambda x: x[0])

    # Return top N materials
    return [
        material
        for score, material in ranked[:top_n]
    ]

def get_top_results_node(state : StatePipeline) : 
    materials_list = state["extract_materials"]
    requirements = state["structured_output"]


    result = rank_materials(materials=materials_list , requirements=requirements , top_n=10)
    print("===================================finding closest k elements =================================================================================")
    print(result)
    return {"top_materials" : result}


builder = StateGraph(StatePipeline) 

builder.add_node("extract_text" , extract_node)
builder.add_node("structured_output" , structured_output_node)
builder.add_node("extract_materials" , material_extract_node)
builder.add_node("top_materials" , get_top_results_node)


builder.add_edge(START , "extract_text") 
builder.add_edge("extract_text" , "structured_output")
builder.add_edge("structured_output" , "extract_materials")
builder.add_edge("extract_materials" , "top_materials") 
builder.add_edge("top_materials" , END)


app = builder.compile() 

response = app.invoke({"raw_input" : "I want silicon-based materials with a band gap between 1 and 3 eV and density below 5 g/cm³. Exclude lead and mercury."})



print("Final response")
print(response["top_materials"])
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print("\n")
print(type(response["top_materials"]))