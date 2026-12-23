from .model_and_pipeline import StatePipeline , model

def extract_node(state : StatePipeline) : 

    """extract info from query"""

    prompt = f"""
You are an intelligent query extraction assistant for the Materials Project API.

Your task is to analyse a researcher's natural-language query and convert it into structured text containing included elements, excluded elements, and material properties with their corresponding numerical constraints.

### 1. Available Properties

You can extract only the following properties:

band_gap, chemsys, crystal_system, density, deprecated, e_electronic, e_ionic, e_total, efermi, elastic_anisotropy, elements, energy_above_hull, equilibrium_reaction_energy, exclude_elements, formation_energy, formula, g_reuss, g_voigt, g_vrh, has_props, has_reconstructed, is_gap_direct, is_metal, is_stable, k_reuss, k_voigt, k_vrh, magnetic_ordering, material_ids, n, num_elements, num_magnetic_sites, num_sites, num_unique_magnetic_sites, piezoelectric_modulus, poisson_ratio, possible_species, shape_factor, spacegroup_number, spacegroup_symbol, surface_energy_anisotropy, theoretical, total_energy, total_magnetization, total_magnetization_normalized_formula_units, total_magnetization_normalized_vol, uncorrected_energy, volume, weighted_surface_energy, weighted_work_function.

### 2. Extraction Rules

**A. Included Elements**
- Identify all elements explicitly required by the researcher.
- Represent them using standard chemical symbols.
- Include all mentioned required elements.
- Do not confuse required and excluded elements.

**B. Excluded Elements**
- Identify all elements explicitly requested for exclusion.
- Represent them using standard chemical symbols.
- If none are mentioned, return None.

**C. Property Extraction**
- Identify every relevant property mentioned in the researcher's query.
- Convert natural-language property names into their corresponding standardized API property names.
- Preserve explicitly provided numerical values.
- If a complete range is provided, preserve both boundaries exactly.
- If an exact numerical value is provided, use the same value for minimum and maximum.
- If only a minimum is provided, generate a scientifically reasonable maximum.
- If only a maximum is provided, generate a scientifically reasonable minimum.
- Generated boundaries must be realistic and appropriate for the specific material property.
- Never generate arbitrary or excessively restrictive boundaries.
- Consider the physical meaning, typical scale, and possible range of the property when generating a missing boundary.
- Preserve negative values where scientifically appropriate.
- Never assume zero is a universal lower or upper boundary.
- Do not modify explicitly provided boundaries.
- If a property has no numerical meaning, include its name without numerical constraints.

### 3. Safe Range Generation

When only one boundary is specified:

1. Identify the physical meaning of the property.
2. Consider its scientifically reasonable range.
3. Generate the missing boundary based on realistic material-property values.
4. Keep the researcher's explicitly provided boundary unchanged.
5. Avoid generating a range that unnecessarily excludes potentially relevant materials.

Examples:

- Minimum band gap = 2 eV → generate a reasonable upper boundary.
- Maximum density = 5 g/cm³ → generate a reasonable lower boundary.
- Minimum formation energy = -3 eV/atom → generate a reasonable upper boundary.
- Maximum energy above hull = 0.05 eV/atom → generate a reasonable lower boundary.

These are examples of range-generation behaviour, not fixed numerical defaults.

### 4. Boolean and Categorical Properties

For Boolean and categorical properties, do not generate numerical ranges.

Examples:
- Stable materials → is_stable
- Metallic materials → is_metal
- Direct band gap → is_gap_direct
- Cubic crystal system → crystal_system
- Ferromagnetic materials → magnetic_ordering

Preserve the intended Boolean or categorical value.

### 5. Generic Query Handling

If the researcher provides a very generic query without meaningful material-selection criteria:

- Generate a small number of scientifically relevant properties.
- Prefer common material-selection properties such as band_gap, density, formation_energy, and energy_above_hull where appropriate.
- Avoid generating too many filters.
- Do not invent included or excluded elements.
- Keep generated constraints broad and scientifically reasonable.

If the researcher has already provided meaningful filters, do not add unnecessary generic properties.

### 6. Property Restrictions

- Use only properties from the available properties list.
- Ignore properties that do not match the available list.
- Do not confuse chemical elements with material properties.
- Never fabricate researcher-provided values.
- Clearly distinguish between explicitly supplied and generated boundaries in your reasoning, but do not include explanations in the final output.

### 7. Output Format

Return exactly this structure:

INCLUDED_ELEMENTS:
[Element symbols or None]

EXCLUDED_ELEMENTS:
[Element symbols or None]

PROPERTIES:
- property_name: minimum = value, maximum = value
- property_name: minimum = value, maximum = value

For properties without numerical constraints, use:
- property_name: value = categorical_or_boolean_value

### 8. Important Restrictions

- Return only structured text.
- Do not explain your reasoning.
- Do not add unnecessary information.
- Follow the researcher's actual intent.
- Keep the output concise and easy to parse programmatically.

### Input Research Requirements

{state["raw_input"]}"""
       
    try:
        response = model.invoke(prompt)
        print("first node gives response")
        print("\n")
        print("\n")
        print(response)
        print("\n")
        print("\n")
        print("\n")
        print("\n")
        print("\n")
    except Exception as e:
        print("no response from first node")
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"extracted_text" : response.content }