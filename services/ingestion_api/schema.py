from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime


class AlertEvent(BaseModel):
    alert_id: str
    service: str
    type: str
    severity: str
    description: Optional[str] = None
    metadata: Optional[Dict] = {}
    created_at: datetime