from .model_and_pipeline import StatePipeline , model

def extract_node(state : StatePipeline) : 

    """extract info from query"""

    prompt = f"""
        You are a materials research requirement normalization assistant.

        Your task is to convert the researcher's natural-language requirements
        into a standardized materials-screening specification.

        Return ONLY a Markdown table with these columns:
        `Information` and `Extracted result`.

        ### Rules

        1. Preserve all explicitly stated requirements, chemical elements,
        numerical values, units, and constraints.

        2. Normalize chemical elements into standard chemical symbols.
        Example: Silicon -> Si, Lead -> Pb, Mercury -> Hg.

        3. Every material property MUST have a numerical screening range
        with a minimum and maximum value.

        4. Handle property ranges as follows:

        - If the researcher already provides both minimum and maximum,
            preserve them exactly. Do not modify them.

        - If the researcher provides only a minimum, preserve that
            minimum and generate a reasonable maximum.

        - If the researcher provides only a maximum, preserve that
            maximum and generate a reasonable minimum.

        - If the researcher provides a target value, generate a
            reasonable range around that target.

            Example:
            Target band gap = 2 eV
            Generated range = 1.8 to 2.2 eV

        - If the researcher provides no numerical range or target,
            generate a reasonable screening range based on established
            scientific knowledge of that material property.

        5. Never modify an explicitly provided numerical value.
        Only generate the missing boundary.

        6. Generated boundaries must be scientifically reasonable,
        use the same unit as the original property, and must satisfy:
        minimum < maximum.

        7. Do not invent chemical elements, material properties,
        or constraints that are not relevant to the research query.

        8. For optimization requests:
        - "As low as possible" means minimize.
        - "As high as possible" means maximize.
        - Preserve this optimization preference in a separate row.
        - If no optimization preference is specified, write
            "Not specified".

        9. If a property has conflicting constraints, do not silently
        resolve the conflict. Clearly mention it in the table.

        10. Clearly identify whether each range is:
            - User-provided
            - AI-generated
            - Partially user-provided and partially AI-generated

        ### Expected output format

        | Information | Extracted result |
        |---|---|
        | Required elements | Si |
        | Excluded elements | Pb, Hg |
        | Property | Band gap |
        | Minimum | 1 eV |
        | Maximum | 3 eV |
        | Range source | User-provided |
        | Property | Density |
        | Minimum | 2 g/cm³ |
        | Maximum | 5 g/cm³ |
        | Range source | AI-generated |
        | Optimization preference | Formation energy: Minimize |

        ### Researcher's original query

        {state["raw_input"]}

        Return only the Markdown table.
        """

    try:
        response = model.invoke(prompt)
    except Exception as e:
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"extracted_text" : response.content }

