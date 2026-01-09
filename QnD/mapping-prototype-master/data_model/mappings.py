from data_model.sql_model import SqlDataPoint, SqlModel, SqlTable
from data_model.openehr_model import OpenEhrDataPoint,Template
from pydantic import BaseModel, Field
from typing import List

class Mapping(BaseModel):
    openEhrDataPoints: List[OpenEhrDataPoint] = Field(
        ..., description="List of openEHR data points being mapped."    
    )
    SqlDataPoints: List[SqlDataPoint] = Field(
        ..., description="List of SQL data points being mapped."    
    )

class Mapping_Context(BaseModel):
    templalte_context: str = Field(
        ..., description="Contextual information about the openEHR template."   
    )
    sql_context: str = Field(
        ..., description="Contextual information about the SQL schema."    
    )   
class Mapping_Container(BaseModel):
    mappings: List[Mapping] = Field(
        ..., description="List of mappings between openEHR data points and SQL data points."
    )
    context: Mapping_Context = Field(
        ..., description="Contextual information for the mapping."    
    )   

class Pyhton_Method(BaseModel):
    method_code: str = Field(
        ..., description="The Python code for the data extraction method."    
    )
    mapping: Mapping = Field(
        ..., description="The mapping used in the method."  
    )

