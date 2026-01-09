from pydantic import BaseModel, Field
from typing import List

class OpenEhrDataPoint(BaseModel):
    """
    Represents a data point in an openEHR archetype.
    """

    name: str = Field(..., description="Name of the data point")
    aql_path: str = Field(..., description="AQL path of the data point")
    description: str | None = Field(None, description="Description of the data point")
    pyton_type: str = Field(..., description="Data type of the data point")

class Template(BaseModel):
    """
    Represents an openEHR template.
    """

    template_id: str = Field(..., description="Identifier of the template")
    description: str | None = Field(None, description="Description of the template")
    data_points: list[OpenEhrDataPoint] = Field(
        ..., description="List of data points in the template"
    )
def blood_pressure_template() -> Template:
    """
    Example openEHR template for blood pressure measurement.
    """
    return Template(
        template_id="blood_pressure.v1",
        description="Template for recording blood pressure measurements",
        data_points=[
            OpenEhrDataPoint(
                name="Systolic Blood Pressure",
                aql_path="/data[at0001]/events[at0006]/data[at0003]/items[at0004]",
                description="Systolic blood pressure in mmHg (60-250)",
                pyton_type="int",
            ),
            OpenEhrDataPoint(
                name="Diastolic Blood Pressure",
                aql_path="/data[at0001]/events[at0006]/data[at0003]/items[at0005]",
                description="Diastolic blood pressure in mmHg (40-150)",
                pyton_type="int",
            ),
            OpenEhrDataPoint(
                name="Measurement Time",
                aql_path="/data[at0001]/events[at0006]/time",
                description="Time of the blood pressure measurement (ISO 8601 format)",
                pyton_type="str",
            ),
        ],
    )
def vital_signs_template() -> Template:
    """
    Example openEHR template for vital signs recording.
    """
    return Template(
        template_id="vital_signs.v1",
        description="Template for recording vital signs",
        data_points=[
            OpenEhrDataPoint(
                name="Age",
                aql_path="/data[at0001]/items[at0002]",
                description="Patient age in years (0-120)",
                pyton_type="int",
            ),
            OpenEhrDataPoint(
                name="Body Mass Index",
                aql_path="/data[at0001]/items[at0003]",
                description="Body Mass Index (BMI) in kg/m² (10.0-60.0)",
                pyton_type="float",
            ),
            OpenEhrDataPoint(
                name="Smoking Status",
                aql_path="/data[at0001]/items[at0004]",
                description="Current smoking status (values: current, former, never)",
                pyton_type="str",
            ),
            OpenEhrDataPoint(
                name="Quit Date",
                aql_path="/data[at0001]/items[at0005]",
                description="Date when patient quit smoking (YYYY-MM-DD format)",
                pyton_type="str",
            ),
        ],
    )
def lung_rate_template() -> Template:
    """
    Example openEHR template for lung rate measurement.
    """
    return Template(
        template_id="lung_rate.v1",
        description="Template for recording lung rate measurements",
        data_points=[
            OpenEhrDataPoint(
                name="Lung Rate",
                aql_path="/data[at0001]/events[at0006]/data[at0003]/items[at0004]",
                description="Lung rate in breaths per minute (5-60)",
                pyton_type="int",
            ),
            OpenEhrDataPoint(
                name="Measurement Time",
                aql_path="/data[at0001]/events[at0006]/time",
                description="Time of the lung rate measurement (ISO 8601 format)",
                pyton_type="str",
            ),
        ],
    )
class Template_List(BaseModel):
    """
    Represents a list of openEHR templates.
    """

    templates: List[Template] = Field(..., description="List of openEHR templates" )

def get_all_templates() -> Template_List:
    """         
    Returns a list of all example openEHR templates.
    """
    return Template_List(templates=[blood_pressure_template(), vital_signs_template(), lung_rate_template()])

class Template_ids(BaseModel):
    """
    Represents a list of openEHR template IDs.
    """

    template_ids: List[str] = Field(..., description="List of openEHR template IDs" )