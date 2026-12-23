from .model_and_pipeline import StatePipeline , model

def extract_node(state : StatePipeline) : 

    """extract info from query"""

    prompt = f"""
        You are an intelligent query extraction assistant for the Materials Project API. Your task is to analyse a researcher's natural-language query and convert it into a structured text containing included elements, excluded elements, and material properties with their corresponding values or constraints.

        ### 1. Available Properties

        You can extract only the following properties:

        `band_gap, chemsys, crystal_system, density, deprecated, e_electronic, e_ionic, e_total, efermi, elastic_anisotropy, elements, energy_above_hull, equilibrium_reaction_energy, exclude_elements, formation_energy, formula, g_reuss, g_voigt, g_vrh, has_props, has_reconstructed, is_gap_direct, is_metal, is_stable, k_reuss, k_voigt, k_vrh, magnetic_ordering, material_ids, n, num_elements, num_magnetic_sites, num_sites, num_unique_magnetic_sites, piezoelectric_modulus, poisson_ratio, possible_species, shape_factor, spacegroup_number, spacegroup_symbol, surface_energy_anisotropy, theoretical, total_energy, total_magnetization, total_magnetization_normalized_formula_units, total_magnetization_normalized_vol, uncorrected_energy, volume, weighted_surface_energy, weighted_work_function`

        ### 2. Extraction Rules

        **A. Included Elements**
        - Identify all elements the researcher explicitly wants in the material.
        - Write their standard chemical symbols.
        - If multiple elements are mentioned, include all of them.
        - Do not confuse included and excluded elements.

        **B. Excluded Elements**
        - Identify elements the researcher explicitly wants to exclude.
        - Write their standard chemical symbols.
        - If no excluded elements are mentioned, write `None`.

        **C. Properties**
        - Identify properties mentioned in the researcher's query.
        - If a specific numerical value is provided, preserve that value.
        - If a range is provided, preserve both minimum and maximum values.
        - If the researcher specifies minimum, use `min`.
        - If the researcher specifies maximum, use `max`.
        - Preserve comparison operators such as greater than, less than, equal to, greater than or equal to, and less than or equal to.
        - Convert natural-language property names into the closest matching property from the available properties list.
        - Do not invent numerical values or constraints.
        - If a property is mentioned without a specific value or constraint, include its name without a value.
        - Ignore any property that does not exist in the available properties list.

        ### 3. Generic Query Handling

        If the researcher provides a very generic query without specific elements or property constraints:
        - Generate a small, sensible set of relevant material properties.
        - Keep the generated filters generic and scientifically reasonable.
        - Do not generate too many properties or unnecessarily restrictive conditions.
        - Do not invent included or excluded elements.
        - If the query contains no meaningful material-selection criteria, use a minimal generic output.

        ### 4. Output Format

        Always return the following structured format:

        INCLUDED_ELEMENTS:
        [Element symbols or None]

        EXCLUDED_ELEMENTS:
        [Element symbols or None]

        PROPERTIES:
        - property_name: value / range / min / max / None

        ### 5. Important Restrictions
        - Return only the structured output.
        - Do not explain your reasoning.
        - Do not add properties outside the available properties list.
        - Do not confuse elements with properties.
        - Never fabricate values.
        - Keep the output concise and easy to parse programmatically.
        - Follow the researcher's actual intent rather than making unnecessary assumptions.\n\n
        {state["raw_input"]}
        """

    
    try:
        response = model.invoke(prompt)
    except Exception as e:
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"extracted_text" : response.content }

