"""
Pydantic schemas for Auto-Auditor validation results.
"""

from pydantic import BaseModel, Field
from typing import Literal


class ValidationResultRequest(BaseModel):
    """Payload from the Auto-Auditor agent with validation outcome."""

    result: Literal["passed", "failed"] = Field(
        ..., description="Validation outcome — passed or failed"
    )
    details: str = Field(
        ..., min_length=1, max_length=5000, description="Evidence or reason for the result"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "result": "failed",
                    "details": "MFA only enabled for 62% users, threshold is 100%",
                }
            ]
        }
    }
