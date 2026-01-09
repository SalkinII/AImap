"""Demo script showing how to use the SQL analyzer with different LLM providers."""

import json
from sql_analyzer import analyze_sql_schema


def main() -> None:
    """Run SQL schema analysis examples."""
    sql_file = "data/schema.sql"

    # Example 1: Using Claude (default)
    print("=" * 70)
    print("Example 1: Analyzing SQL schema with Claude")
    print("=" * 70)
    print("\nTo use Claude:")
    print("  1. Set ANTHROPIC_API_KEY environment variable")
    print("  2. Call: analyze_sql_schema(sql_file, provider='claude')")
    print("\n")

    # Example 2: Using OpenAI
    print("=" * 70)
    print("Example 2: Using OpenAI (GPT-4o)")
    print("=" * 70)
    print("\nTo use OpenAI:")
    print("  1. Set OPENAI_API_KEY environment variable")
    print("  2. Call: analyze_sql_schema(sql_file, provider='openai')")
    print("\n")

    # Example 3: Using Ollama with local llama3.2
    print("=" * 70)
    print("Example 3: Using Ollama (local LLM)")
    print("=" * 70)
    print("\nTo use Ollama:")
    print("  1. Install Ollama from https://ollama.ai")
    print("  2. Run: ollama pull llama3.2")
    print("  3. Run: ollama serve")
    print("  4. Call: analyze_sql_schema(sql_file, provider='ollama')")
    print("           or specify custom model:")
    print("           analyze_sql_schema(sql_file, provider='ollama',")
    print("                            model='llama3.2')")
    print("\n")

    # Example 4: Python code example
    print("=" * 70)
    print("Example 4: Full Python code example")
    print("=" * 70)
    print("""
from sql_analyzer import analyze_sql_schema

# Analyze SQL file with Claude (default model)
result = analyze_sql_schema('data/schema.sql', provider='claude')

# Access the analyzed data
for table in result.tables:
    print(f"Table: {table.table_name}")
    for column in table.columns:
        print(f"  - {column.name}: {column.type}")
        if column.description:
            print(f"    ({column.description})")

# Convert to dictionary for JSON serialization
result_dict = result.model_dump()
import json
json_str = json.dumps(result_dict, indent=2)
print(json_str)
    """)
    print("\n")

    # Example 5: Using different models
    print("=" * 70)
    print("Example 5: Switching between models")
    print("=" * 70)
    print("""
from sql_analyzer import analyze_sql_schema

# Use Claude Sonnet
result = analyze_sql_schema(
    'data/schema.sql',
    provider='claude',
    model='claude-3-5-sonnet-20241022'
)

# Use GPT-4 with higher temperature for more creative analysis
result = analyze_sql_schema(
    'data/schema.sql',
    provider='openai',
    model='gpt-4',
    temperature=0.3
)

# Use Ollama with mistral (must be pulled first)
result = analyze_sql_schema(
    'data/schema.sql',
    provider='ollama',
    model='mistral'
)
    """)
    print("\n")

    # Example 6: Return dictionary format
    print("=" * 70)
    print("Example 6: Getting JSON dictionary output")
    print("=" * 70)
    print("""
from sql_analyzer import analyze_sql_schema_to_dict
import json

# Get result as dictionary instead of SqlModel object
result_dict = analyze_sql_schema_to_dict('data/schema.sql')

# Pretty print as JSON
print(json.dumps(result_dict, indent=2))

# Access data from dictionary
for table in result_dict['tables']:
    print(f"Table: {table['table_name']}")
    """)
    print("\n")


if __name__ == "__main__":
    main()
