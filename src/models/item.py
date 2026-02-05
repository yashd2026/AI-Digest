from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class IngestedItem(BaseModel):
    id: Optional[int] = None  # set when loaded from DB
    source: str
    title: str
    content: Optional[str]
    url: str
    timestamp: datetime
    engagement: int
