from typing import List, Literal, Optional
from pydantic import BaseModel


class SearchResultItem(BaseModel):
    id: str
    type: Literal["patient", "prediction", "disease", "model"]
    label: str
    description: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]

