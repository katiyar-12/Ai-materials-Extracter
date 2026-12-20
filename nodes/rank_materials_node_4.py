from .model_and_pipeline import StatePipeline 

def get_top_results_node(state : StatePipeline) : 
    materials_list = state["extract_materials"]
    requirements = state["structured_output"]


    result = rank_materials(materials=materials_list , requirements=requirements , top_n=10)
    print("===================================finding closest k elements =================================================================================")
    print(result)
    return {"top_materials" : result}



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