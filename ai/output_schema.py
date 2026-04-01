from pydantic import BaseModel
from typing import List

class AIOutput(BaseModel):
    summary: str
    keywords: List[str]
    sentiment: str