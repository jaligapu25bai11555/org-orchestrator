"""
Pydantic schemas for MAP (Measurable Action Point) ingestion.
Accepts ANY category — the routing engine handles unknown categories
via keyword fuzzy matching with fallback to Compliance Team.
"""

from pydantic import BaseModel, Field
from typing import Literal


class MAPIngestRequest(BaseModel):
    """
    Payload received from the NLP-Jurist agent (or manual user input)
    to create a compliance task.

    The `category` field accepts ANY free-form string. The routing engine uses:
      1. Exact match against the routing table
      2. Keyword fuzzy matching (e.g. "api_security" matches "security" → IT Security)
      3. Fallback to Compliance Team for truly unknown categories

    Examples of accepted categories:
      - Standard: cybersecurity, kyc, aml, hr_policy, fraud_monitoring
      - Custom:   esg_reporting, ai_governance, cloud_migration, atm_operations
      - Any:      anything_you_want (routes to Compliance Team via fallback)
    """

    title: str = Field(
        ..., min_length=3, max_length=500,
        description="Title of the compliance action item",
    )
    category: str = Field(
        ..., min_length=2, max_length=100,
        description=(
            "Free-form category for intelligent routing. "
            "Examples: cybersecurity, kyc, aml, hr_policy, fraud_monitoring, "
            "esg_reporting, ai_governance, cloud_migration, vendor_compliance, "
            "data_protection, settlement_systems. Any value is accepted."
        ),
    )
    priority: Literal["low", "medium", "high", "critical"] = Field(
        ..., description="Priority level: low, medium, high, or critical",
    )
    deadline_days: int = Field(
        ..., gt=0, le=365,
        description="Number of days from now to complete the task",
    )
    source: str = Field(
        ..., min_length=1, max_length=200,
        description="Regulatory source (e.g. RBI Circular, SEBI Mandate, Internal Policy)",
    )
    description: str = Field(
        ..., min_length=1, max_length=5000,
        description="Detailed description of the compliance requirement",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Enable MFA for all employees",
                    "category": "cybersecurity",
                    "priority": "high",
                    "deadline_days": 30,
                    "source": "RBI Circular",
                    "description": "All employees must use MFA for all internal systems",
                },
                {
                    "title": "Implement AI model governance framework",
                    "category": "ai_governance",
                    "priority": "medium",
                    "deadline_days": 90,
                    "source": "RBI Discussion Paper on AI",
                    "description": "Establish model risk management covering validation, bias testing, and explainability",
                },
            ]
        }
    }
