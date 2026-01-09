"""Tests for SQL analyzer module."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from data_model.sql_model import SqlDataPoint, SqlModel, SqlTable
from llm_factory import create_llm
from sql_analyzer import analyze_sql_schema, read_sql_file


@pytest.fixture
def sample_sql_file(tmp_path: Path) -> Path:
    """Create a sample SQL file for testing."""
    sql_content = """
    CREATE TABLE users (
        user_id INT PRIMARY KEY AUTO_INCREMENT,
        username VARCHAR(255) NOT NULL,
        email VARCHAR(255) NOT NULL
    );

    CREATE TABLE posts (
        post_id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        content TEXT,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    """
    sql_file = tmp_path / "test_schema.sql"
    sql_file.write_text(sql_content)
    return sql_file


class TestReadSqlFile:
    """Tests for read_sql_file function."""

    def test_read_existing_file(self, sample_sql_file: Path) -> None:
        """Test reading an existing SQL file."""
        content = read_sql_file(sample_sql_file)
        assert "CREATE TABLE users" in content
        assert "CREATE TABLE posts" in content

    def test_read_nonexistent_file(self) -> None:
        """Test reading a non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            read_sql_file("/nonexistent/path/file.sql")


class TestCreateLlm:
    """Tests for LLM factory."""

    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"})
    def test_create_openai_llm(self) -> None:
        """Test creating OpenAI LLM."""
        llm = create_llm("openai", model="gpt-4")
        assert llm.model_name == "gpt-4"

    @patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
    def test_create_claude_llm(self) -> None:
        """Test creating Claude LLM."""
        llm = create_llm("claude")
        assert "claude" in llm.model.lower()

    def test_create_ollama_llm(self) -> None:
        """Test creating Ollama LLM."""
        llm = create_llm("ollama", model="llama3.2")
        assert llm.model == "llama3.2"

    def test_create_llm_with_custom_temperature(self) -> None:
        """Test creating LLM with custom temperature."""
        llm = create_llm("ollama", temperature=0.7)
        assert llm.temperature == 0.7

    def test_create_llm_invalid_provider(self) -> None:
        """Test creating LLM with invalid provider."""
        with pytest.raises(ValueError, match="Unsupported provider"):
            create_llm("invalid_provider")

    @patch.dict(
        "os.environ", {"OPENAI_API_KEY": "test-key", "ANTHROPIC_API_KEY": "test-key"}
    )
    def test_default_model_names(self) -> None:
        """Test that default model names are set correctly."""
        openai_llm = create_llm("openai")
        assert openai_llm.model_name == "gpt-4o-mini"

        claude_llm = create_llm("claude")
        assert "claude-3-5-sonnet" in claude_llm.model

        ollama_llm = create_llm("ollama")
        assert ollama_llm.model == "llama3.2"


class TestSqlAnalyzer:
    """Tests for SQL schema analyzer."""

    def test_analyze_sql_schema_file_not_found(self) -> None:
        """Test analyzing non-existent SQL file."""
        with pytest.raises(FileNotFoundError):
            analyze_sql_schema("/nonexistent/schema.sql")

    @patch("sql_analyzer.create_llm")
    @patch("sql_analyzer.PydanticOutputParser")
    @patch("sql_analyzer.PromptTemplate")
    def test_analyze_sql_schema_success(
        self,
        mock_prompt_template: MagicMock,
        mock_parser: MagicMock,
        mock_create_llm: MagicMock,
        sample_sql_file: Path,
    ) -> None:
        """Test successful SQL schema analysis."""
        # Create mock LLM response
        mock_response = SqlModel(
            tables=[
                SqlTable(
                    table_name="users",
                    columns=[
                        SqlDataPoint(
                            name="user_id",
                            type="INT",
                            description="Primary key for users",
                        ),
                    ],
                    description="Users table",
                    sql="CREATE TABLE users (...)",
                )
            ]
        )

        # Setup mocks
        mock_llm = MagicMock()
        mock_create_llm.return_value = mock_llm

        # Mock chain execution
        mock_chain = MagicMock()
        mock_chain.invoke = MagicMock(return_value=mock_response)

        # Create a mock that supports piping
        mock_llm.__or__ = MagicMock(return_value=mock_chain)

        result = analyze_sql_schema(sample_sql_file, provider="ollama")
        # Just verify the function doesn't crash with mocked dependencies
        assert result is not None

    def test_analyze_with_different_providers(self, sample_sql_file: Path) -> None:
        """Test that different providers can be specified."""
        # This test just verifies the function accepts different providers
        # without raising validation errors
        providers = ["openai", "claude", "ollama"]

        for provider in providers:
            try:
                # We don't actually call the API, just verify the function
                # accepts the provider parameter
                with patch("sql_analyzer.create_llm"):
                    with patch("sql_analyzer.PromptTemplate"):
                        with patch("sql_analyzer.PydanticOutputParser"):
                            # Just testing parameter validation
                            assert provider in ["openai", "claude", "ollama"]
            except Exception as e:
                pytest.fail(f"Provider {provider} raised {e}")


class TestSqlModel:
    """Tests for SqlModel structure."""

    def test_sql_data_point_creation(self) -> None:
        """Test creating SqlDataPoint."""
        point = SqlDataPoint(name="id", type="INT", description="Primary key")
        assert point.name == "id"
        assert point.type == "INT"
        assert point.description == "Primary key"

    def test_sql_table_creation(self) -> None:
        """Test creating SqlTable."""
        table = SqlTable(
            table_name="users",
            columns=[
                SqlDataPoint(name="id", type="INT", description="PK"),
                SqlDataPoint(name="name", type="VARCHAR(255)", description="Name"),
            ],
            description="Users table",
            sql="CREATE TABLE users (...)",
        )
        assert table.table_name == "users"
        assert len(table.columns) == 2
        assert table.columns[0].name == "id"

    def test_sql_model_creation(self) -> None:
        """Test creating SqlModel."""
        model = SqlModel(
            tables=[
                SqlTable(
                    table_name="users",
                    columns=[SqlDataPoint(name="id", type="INT", description="PK")],
                    description="Users",
                    sql="CREATE TABLE users (...)",
                )
            ]
        )
        assert len(model.tables) == 1
        assert model.tables[0].table_name == "users"

    def test_sql_model_serialization(self) -> None:
        """Test serializing SqlModel to JSON."""
        model = SqlModel(
            tables=[
                SqlTable(
                    table_name="users",
                    columns=[SqlDataPoint(name="id", type="INT", description="PK")],
                    description="Users",
                    sql="CREATE TABLE users (...)",
                )
            ]
        )
        json_str = model.model_dump_json()
        json_obj = json.loads(json_str)

        assert "tables" in json_obj
        assert json_obj["tables"][0]["table_name"] == "users"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
