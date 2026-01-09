from pydantic import BaseModel, Field


class SqlDataPoint(BaseModel):
    name: str = Field(..., description="The name of the SQL data point.")
    sql_type: str = Field(
        ..., description="The data type of the SQL data point (e.g., INTEGER, VARCHAR)."
    )
    python_type: str = Field(
        ..., description="The corresponding Python data type for the SQL data point."
    )
    description: str | None = Field(
        None, description="A brief description of the SQL data point."
    )


class SqlTable(BaseModel):
    table_name: str = Field(..., description="The name of the SQL table or View.")
    columns: list[SqlDataPoint] = Field(
        ..., description="A list of data points (columns) in the SQL table or View."
    )
    description: str | None = Field(
        None, description="A brief description of the SQL table or view."
    )
    sql: str = Field(
        ..., description="The SQL query or statement associated with the table or view."
    )


class SqlModel(BaseModel):
    tables: list[SqlTable] = Field(
        ..., description="A list of SQL tables in the model."
    )
