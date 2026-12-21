from pydantic import BaseModel


class ItmRepDeleteRequest(BaseModel):
    carTpCd: str


class ItmRepDeleteResponse(BaseModel):
    result: int
    message: str