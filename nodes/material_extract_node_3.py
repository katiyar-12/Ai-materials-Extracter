from .model_and_pipeline import StatePipeline 
from mp_api.client import MPRester
import os 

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