from pydantic import BaseModel
from typing import Optional

class AnalyzeRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None