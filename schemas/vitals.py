from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Coding(BaseModel):
    system: str
    code: str
    display: Optional[str] = None

class CodeableConcept(BaseModel):
    coding: List[Coding]
    text: Optional[str] = None

class Reference(BaseModel):
    reference: str

class Quantity(BaseModel):
    value: float
    unit: str
    system: str
    code: str

class Device(BaseModel):
    display: str

class Observation(BaseModel):
    resourceType: str = Field("Observation", pattern="^Observation$")
    status: str
    code: CodeableConcept
    subject: Reference
    effectiveDateTime: datetime
    valueQuantity: Quantity
    device: Optional[Device] = None
