from pydantic import BaseModel, Field
from typing import Literal

class GenAINewsEvaluation(BaseModel):
    relevance_score: float = Field(ge=0, le=1)
    topic: str
    why_it_matters: str
    target_audience: str
    decision: Literal["keep", "drop"]
