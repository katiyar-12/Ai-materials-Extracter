from .model_and_pipeline import StatePipeline 
from mp_api.client import MPRester
import os 

def material_extract_node(state : StatePipeline) :

    """extract materials from matrials dataset with the help of material dataset api"""

    obj = state["structured_output"] 
    search_params = create_params(obj)

    try : 
        with MPRester(os.getenv("MATERIAL_DATASET_API")) as mpr:
            results = mpr.materials.summary.search(**search_params)
            print("third node gives response")
            print("\n")
            print("\n")
            print("\n")
            # print(results)
            print("\n")
            print("\n")
    except Exception as e:
        print("third node failed")
        raise RuntimeError(f"Report generation failed: {e}") from e

    
    results_data = []

    for material in results:

        data = {
        "material_id": str(material.material_id),
        "formula": material.formula_pretty,
        "band_gap": material.band_gap,
        "density": material.density,

        # Map formation_energy_per_atom to formation_energy
        "formation_energy": material.formation_energy_per_atom,
        "formation_energy_per_atom": material.formation_energy_per_atom,

        "energy_above_hull": material.energy_above_hull,
        "is_stable": material.is_stable,

        "volume": material.volume
    }

        results_data.append(data)
  
    return {"extract_materials" : results_data}


def create_params(obj):

    search_params = {
        "fields": [
        "material_id",
        "formula_pretty",
        "band_gap",
        "density",
        "formation_energy_per_atom",
        "volume",
        "energy_above_hull",
        "is_stable"
    ]
    }

    # Element filters
    if obj.required_elements:
        search_params["elements"] = obj.required_elements

    if obj.excluded_elements:
        search_params["exclude_elements"] = obj.excluded_elements

    # Numerical properties supporting min/max ranges
    RANGE_PROPERTIES = {
        "band_gap",
        "density",
        "e_electronic",
        "e_ionic",
        "e_total",
        "efermi",
        "elastic_anisotropy",
        "energy_above_hull",
        "equilibrium_reaction_energy",
        "formation_energy",
        "g_reuss",
        "g_voigt",
        "g_vrh",
        "k_reuss",
        "k_voigt",
        "k_vrh",
        "n",
        "num_elements",
        "num_sites",
        "num_magnetic_sites",
        "num_unique_magnetic_sites",
        "piezoelectric_modulus",
        "poisson_ratio",
        "shape_factor",
        "surface_energy_anisotropy",
        "total_energy",
        "total_magnetization",
        "total_magnetization_normalized_formula_units",
        "total_magnetization_normalized_vol",
        "uncorrected_energy",
        "volume",
        "weighted_surface_energy",
        "weighted_work_function"
    }

    # Boolean properties
    BOOLEAN_PROPERTIES = {
        "deprecated",
        "has_reconstructed",
        "is_gap_direct",
        "is_metal",
        "is_stable",
        "theoretical"
    }

    # Categorical properties
    CATEGORICAL_PROPERTIES = {
        "crystal_system",
        "magnetic_ordering"
    }

    # Other supported properties
    DIRECT_PROPERTIES = {
        "chemsys",
        "formula",
        "material_ids",
        "spacegroup_number",
        "spacegroup_symbol",
        "has_props",
        "possible_species"
    }


    unsupported_properties = []

    for prop in obj.properties:

        name = prop.name

        if name in RANGE_PROPERTIES:
            if prop.minimum is None and prop.maximum is None:
                continue

            api_name = {
                "formation_energy": "formation_energy_per_atom"
            }.get(name, name)

            search_params[api_name] = (
                prop.minimum,
                prop.maximum
            )
        elif name in BOOLEAN_PROPERTIES:

            if prop.value is not None:
                search_params[name] = prop.value

        elif name in CATEGORICAL_PROPERTIES:

            if prop.value is not None:
                search_params[name] = prop.value

        elif name in DIRECT_PROPERTIES:

            if prop.value is not None:
                value = prop.value

                if name in {"has_props", "possible_species"}:
                    value = [value]

                if name == "spacegroup_number":
                    value = int(value)

                search_params[name] = value

        elif name in {"elements", "exclude_elements"}:
            # Already handled through the element lists.
            continue

        else:
            unsupported_properties.append(name)

    if unsupported_properties:
        raise ValueError(
            f"Unsupported properties: {unsupported_properties}"
        )

    return search_params