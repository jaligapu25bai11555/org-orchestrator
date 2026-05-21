"""
Audit Schemas — Response shapes for the /audit endpoints.
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AuditLogOut(BaseModel):
    id:            str
    task_id:       Optional[str] = None
    action:        str
    actor:         Optional[str] = None
    details:       Optional[str] = None
    metadata_json: Optional[str] = None
    created_at:    datetime

    model_config = {"from_attributes": True}


class AuditLogListOut(BaseModel):
    total:  int
    limit:  int
    offset: int
    logs:   List[AuditLogOut]
