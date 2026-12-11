from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)


class SourceOut(BaseModel):
    document_name: str
    page_number: int
    chunk_id: str
    text: str
    score: float


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
    refused: bool