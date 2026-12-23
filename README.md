# AI Materials Discovery and Ranking System

I am building an AI-powered materials discovery system that helps researchers find materials based on their research requirements.

The main idea behind this project is that instead of manually searching through thousands of materials in a scientific database, a researcher can simply describe what kind of material they are looking for in normal English, and my system will try to find the closest matching materials.

## What I am trying to build

I am using LLMs and LangGraph to create a workflow that can understand research queries and convert them into structured requirements.

For example, a researcher can ask:

"Find silicon-based materials with a band gap between 1 and 3 eV and density below 5 g/cm³. Also exclude lead and mercury."

My system will process this query and follow multiple steps to find the relevant materials.

## How my project works

**1. Research Query**

First, the researcher gives a query describing the material they want to find. The query can be in normal English and doesn't need to follow any particular format.

**2. Information Extraction**

I use an LLM to extract important information from the query, such as required elements, excluded elements, material properties and their ranges.

**3. Requirement Preparation**

Sometimes the researcher might not provide information in a proper or structured way. So I have added another step where the LLM prepares and organizes the extracted information before moving forward.

**4. Pydantic Structured Output**

After preparing the requirements, I convert them into a Pydantic structured output. This makes sure that the information follows a proper schema and can be used by the next part of my workflow.

**5. Materials Project API**

I use the Materials Project API to search for materials based on the structured requirements.

The API can return thousands of materials, so getting the data is not enough. I also need a way to identify which materials are actually closest to what the researcher wants.

**6. Material Ranking**

For this, I have created a separate node that uses custom Python logic to rank the retrieved materials.

Instead of just showing random matching materials, my goal is to find the closest 10 materials based on how well they satisfy the given research requirements.

**7. Streamlit and FastAPI**

I am connecting the complete workflow with Streamlit for the user interface and FastAPI for backend API communication.

## Tech Stack

- Python
- LangGraph
- LangChain
- LLM (Groq)
- Pydantic
- Materials Project API
- FastAPI
- Streamlit

## Project Structure

```text
project/
│
├── nodes/
│   ├── material_extract_node.py
│   ├── model_and_pipeline.py
│   ├── pydantic_output_node.py
│   ├── rank_materials_node.py
│   └── structure_text_node.py
│
├── app.py
├── fast_api.py
├── main.py
│
├── requirements.txt
├── .env
└── .gitignore
```

## Running the Project

Clone the repository:

```bash
git clone <repository-url>
cd <repository-name>
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

Add your API keys inside a `.env` file:

```env
GROQ_API_KEY=your_api_key
MP_API_KEY=your_api_key
```

Run the Streamlit application:

```bash
streamlit run app.py
```

Run the FastAPI server:

```bash
uvicorn fast_api:app --reload
```

## What I want to improve next

- Make the ranking logic more accurate.
- Handle more complex research queries.
- Add more material properties for searching.
- Improve how the system handles missing information.
- Make the ranking process more explainable.

## My Goal

I started building this project because I wanted to work on something more than a basic chatbot.

I wanted to build a system where an LLM is not just answering questions but is actually doing useful work through multiple connected steps.

I am trying to combine LLMs, scientific datasets and traditional Python logic to make a useful tool for materials discovery.
