from .model_and_pipeline import StatePipeline , model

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
