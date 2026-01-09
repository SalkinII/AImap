"""SQL schema analyzer using LangChain and LLMs."""

import json
from pathlib import Path
from typing import Literal

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from data_model.sql_model import SqlModel, SqlTable
from data_model.openehr_model import Template_ids,get_all_templates,Template
from data_model.mappings import Mapping,Mapping_Container,Mapping_Context,Pyhton_Method
from llm_factory import create_llm


def read_sql_file(file_path: str | Path) -> str:
    """
    Read SQL file content.

    Args:
        file_path: Path to the SQL file

    Returns:
        SQL file content as string
    """
    with open(file_path, "r") as f:
        return f.read()
def create_Python_Method(mapping:Mapping,mapping_context:Mapping_Context , provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0,) -> Pyhton_Method:
    """    
    Create a Python method for data extraction based on the provided mapping.
    Args:
        mapping: The mapping between SQL data points and openEHR data points
        mapping_context: Contextual information for the mapping
        provider: LLM provider to use ("openai", "claude", "ollama
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)
    Returns:
        Pyhton_Method containing the generated Python code  
     
    
    """
    # Create LLM instance
    llm = create_llm(provider=provider, model=model, temperature=temperature)
    # Set up output parser
    parser = PydanticOutputParser(pydantic_object=Pyhton_Method)
    # Create prompt template
    prompt = PromptTemplate(
        template=(
            "Generate a Python method that transforms SQL data to openEHR format.\n\n"
            "Method Signature:\n"
            "def mapping(input: dict[str, Any]) -> dict[str, Any]\n\n"
            "Input Dictionary:\n"
            "- Keys: SQL column names (as strings)\n"
            "- Values: Column values with types matching the SQL schema (int, str, float, date, datetime, etc.)\n"
            "- Example: {{'birth_date': date(1990, 1, 15), 'weight': Decimal('75.5'), 'status': 'current'}}\n\n"
            "Output Dictionary:\n"
            "- Keys: openEHR AQL paths (as strings)\n"
            "- Values: Transformed data ready for openEHR, or None if unmappable\n"
            "- Example: {{'/data[at0001]/items[at0002]': 34, '/data[at0001]/items[at0003]': 23.5}}\n\n"
            "Implementation Requirements:\n"
            "- Handle type conversions (e.g., Decimal to float, date to int for age)\n"
            "- Handle missing/null values gracefully\n"
            "- Perform calculations if needed (e.g., BMI from weight and height)\n"
            "- Map categorical values if required (e.g., 'current_smoker' -> 'current')\n"
            "- Use the simplest implementation. Do not try to generalise\n"
            "- Include error handling and validation\n\n"
            "Mapping Rules:\n{mapping}\n\n"
            "Mapping Context (additional context):\n{mapping_context}\n\n"
            "Return the Python method code as a valid JSON object matching this structure:\n"
            "{format_instructions}\n\n"
        ),
        input_variables=["mapping","mapping_context"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    # Create chain
    chain = prompt | llm | parser       
    # Run analysis
    result = chain.invoke({"mapping": mapping.model_dump_json(),"mapping_context": mapping_context.model_dump_json()})  
    return result   

def create_mapping(sql_model: SqlModel, template:Template , provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0, ) -> Mapping_Container: 
    """
    Create mappings between SQL model and openEHR template.
    Args:
        sql_model: The analyzed SQL model
        template: The openEHR template to map to
        provider: LLM provider to use ("openai", "claude", "ollama")
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)
    Returns:
        Mapping_Container containing the generated mappings
    """ 
    # Create LLM instance
    llm = create_llm(provider=provider, model=model, temperature=temperature)
    # Set up output parser
    parser = PydanticOutputParser(pydantic_object=Mapping_Container)
    # Create prompt template
    prompt = PromptTemplate(
        template=(
            "Create mappings between SQL columns and openEHR data points.\n\n"
            "Task:\n"
            "For each openEHR data point in the template, identify the SQL columns needed "
            "to derive or directly populate it. A single openEHR data point may require:\n"
            "- One SQL column (direct mapping)\n"
            "- Multiple SQL columns (requiring calculation or transformation)\n\n"
            "For each mapping, explain:\n"
            "- Which SQL columns are required\n"
            "- Which openEHR data point(s) they populate\n"
            "- What transformation or calculation is needed (if any)\n\n"
            "SQL Schema Analysis (available data):\n{sql_model}\n\n"
            "Target openEHR Template (required data points):\n{template}\n\n"
            "Return the mappings as a valid JSON object matching this structure:\n"
            "Minimize the number of data points per mapping while maximiseing the number of mappings"
            "{format_instructions}\n\n"
        ),
        input_variables=["sql_model","template"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    # Create chain
    chain = prompt | llm | parser
    # Run analysis
    result = chain.invoke({"sql_model": sql_model.model_dump_json(),"template": template.model_dump_json()})
    return result
def find_View(sql_model: SqlModel,  template:Template  , provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0,) -> SqlTable:  
    """
    Find relevant SQL View for the given openEHR template.
    Args:
        sql_model: The analyzed SQL model
        template: The openEHR template to find a view for
        provider: LLM provider to use ("openai", "claude", "ollama")
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)
    Returns:
        SqlTable containing the relevant SQL View
    """
    # Create LLM instance
    llm = create_llm(provider=provider, model=model, temperature=temperature)   
    # Set up output parser
    parser = PydanticOutputParser(pydantic_object=SqlTable)
    # Create prompt template
    prompt = PromptTemplate(
        template=(
            "Design a logical SQL view (table specification) that combines data needed "
            "for the provided openEHR template.\n\n"
            "Requirements:\n"
            "- Use INNER JOINs for required relationships, LEFT JOINs for optional data\n"
            "- Select only raw SQL columns; NO calculations or transformations\n"
            "- Use clear, descriptive column aliases if needed\n"
            "- Minimize the view scope: include only columns relevant to the template\n"
            "- Include the join logic in the SQL definition\n\n"
            "SQL Schema Analysis:\n{sql_model}\n\n"
            "Target openEHR Template:\n{template}\n\n"
            "For each column in the view, provide:\n"
            "- Column name and source table\n"
            "- SQL data type and corresponding Python type\n"
            "- Clear description of what the column represents\n\n"
            "Return the view specification as a valid JSON object matching this structure:\n"
            "{format_instructions}\n\n"
        ),
        input_variables=["sql_model","template"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    # Create chain
    chain = prompt | llm | parser       
    # Run analysis
    result = chain.invoke({"sql_model": sql_model.model_dump_json(),"template": template.model_dump_json()})
    return result

def find_template_ids(sql_model: SqlModel,     provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0,) -> Template_ids:
    """
    Find relevant openEHR template IDs for the given SQL model. 
    Args:
        sql_model: The analyzed SQL model
        provider: LLM provider to use ("openai", "claude", "ollama")
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)
    Returns:
        Template_ids containing the relevant template IDs
    """ 

    templte_list=get_all_templates()
    print("Available Templates:", list( map(lambda t: t.template_id,templte_list.templates)))
    # Create LLM instance
    llm = create_llm(provider=provider, model=model, temperature=temperature)   
    # Set up output parser
    parser = PydanticOutputParser(pydantic_object=Template_ids)
    # Create prompt template
    prompt = PromptTemplate(
        template=(
            "Identify which openEHR templates are compatible with the provided SQL schema.\n\n"
            "Task:\n"
            "For each available template, determine if its data points can be populated from "
            "the SQL schema columns. Return only template IDs where at least 70% of the template's "
            "key data points have corresponding SQL columns (exact or derived).\n\n"
            "SQL Schema Analysis:\n{sql_model}\n\n"
            "Available Templates:\n{templte_list}\n\n"
            "Return the selected template IDs as a valid JSON object matching this structure:\n"
            "{format_instructions}\n\n"
        ),
        input_variables=["sql_model","templte_list"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    # Create chain
    chain = prompt | llm | parser
    
    # Run analysis
    result = chain.invoke({"sql_model": sql_model.model_dump_json(),"templte_list": templte_list.model_dump_json()})
    return result

def analyze_sql_schema(
    sql_file_path: str | Path,
    provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0,
) -> SqlModel:
    """
    Analyze a SQL schema and return a structured SqlModel.

    Args:
        sql_file_path: Path to the SQL file to analyze
        provider: LLM provider to use ("openai", "claude", "ollama")
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)

    Returns:
        SqlModel containing the analyzed schema

    Raises:
        FileNotFoundError: If SQL file not found
        ValueError: If LLM analysis fails
    """
    # Read SQL file
    sql_file_path = Path(sql_file_path)
    if not sql_file_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file_path}")

    sql_content = read_sql_file(sql_file_path)

    # Create LLM instance
    llm = create_llm(provider=provider, model=model, temperature=temperature)

    # Set up output parser
    parser = PydanticOutputParser(pydantic_object=SqlModel)

    # Create prompt template
    prompt = PromptTemplate(
        template=(
            "Analyze the following SQL schema and extract structured information about "
            "all tables and their columns.\n\n"
            "For each table, identify:\n"
            "- Table name and purpose\n"
            "- Column name, SQL data type, corresponding Python type\n"
            "- Meaningful description based on SQL comments and column names\n"
            "- Relationships (foreign keys, uniqueness constraints)\n\n"
            "SQL Schema:\n{sql_content}\n\n"
            "Return the analysis as a valid JSON object matching this structure:\n"
            "{format_instructions}\n\n"
            "Ensure all descriptions are clear and detailed for integration planning."
        ),
        input_variables=["sql_content"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    # Create chain
    chain = prompt | llm | parser

    # Run analysis
    result = chain.invoke({"sql_content": sql_content})

    return result


def analyze_sql_schema_to_dict(
    sql_file_path: str | Path,
    provider: Literal["openai", "claude", "ollama", "mistral"] = "claude",
    model: str | None = None,
    temperature: float = 0.0,
) -> dict:
    """
    Analyze a SQL schema and return a dictionary representation.

    Args:
        sql_file_path: Path to the SQL file to analyze
        provider: LLM provider to use ("openai", "claude", "ollama")
        model: Specific model to use. If None, uses provider default.
        temperature: Temperature for model responses (0.0-1.0)

    Returns:
        Dictionary representation of the analyzed schema
    """
    sql_model = analyze_sql_schema(sql_file_path, provider, model, temperature)
    return json.loads(sql_model.model_dump_json())
