from .model_and_pipeline import StatePipeline 

def get_top_results_node(state : StatePipeline) : 
    materials_list = state["extract_materials"]
    requirements = state["structured_output"]

    try : 
        result = rank_materials(materials=materials_list , requirements=requirements , top_n=10)
        print("fourth node gives response")
        print("\n")
        print("\n")
        print(result)
        print("\n")
        print("\n")
        print("\n")
        print("\n")
    except Exception as e:
        print("fourth node failed")
        raise RuntimeError(f"Report generation failed: {e}") from e
    
    return {"top_materials" : result}


def rank_materials(materials, requirements, top_n=10, *, strict_missing=False):
    ranked = []

    for material in materials:
        total_score = 0.0
        valid_properties = 0
        invalid_material = False

        for prop in requirements.properties:
            name = prop.name
            minimum = prop.minimum
            maximum = prop.maximum

            value = material.get(name)
            if value is None:
                if strict_missing:
                    invalid_material = True
                    break
                continue

            # Optional: handle boolean/categorical exact constraints if present
            if isinstance(value, bool) or isinstance(value, str):
                expected = getattr(prop, "value" , None)
                if expected is not None:
                    total_score += 0.0 if value == expected else 1.0
                    valid_properties += 1
                continue

            # Both bounds specified
            if minimum is not None and maximum is not None:
                if minimum > maximum:
                    raise ValueError(f"Minimum cannot exceed maximum for {name}")

                if minimum == maximum:
                    # Exact target match (normalized by magnitude)
                    scale = max(abs(minimum), 1e-6)
                    score = abs(value - minimum) / scale
                else:
                    # 0 inside [min, max], scaled penalty outside
                    if value < minimum:
                        score = (minimum - value) / (maximum - minimum)
                    elif value > maximum:
                        score = (value - maximum) / (maximum - minimum)
                    else:
                        score = 0.0

            # Only minimum specified
            elif minimum is not None:
                score = (minimum - value) / max(abs(minimum), 1.0) if value < minimum else 0.0

            # Only maximum specified
            elif maximum is not None:
                score = (value - maximum) / max(abs(maximum), 1.0) if value > maximum else 0.0

            else:
                continue

            total_score += score
            valid_properties += 1

        if invalid_material or valid_properties == 0:
            continue

        average_score = total_score / valid_properties
        ranked.append((average_score, material))

    ranked.sort(key=lambda x: x[0])
    return [material for _, material in ranked[:top_n]]