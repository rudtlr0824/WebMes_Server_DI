from pydantic import BaseModel


class MoldDeleteRequest(BaseModel):
    gbn: str


class MoldDeleteResponse(BaseModel):
    result: int
    message: str