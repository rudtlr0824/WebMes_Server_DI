from pydantic import BaseModel


class EqMoldDeleteRequest(BaseModel):
    eqNo: str
    moldCd: str
    moldSeq: int


class EqMoldDeleteResponse(BaseModel):
    result: int
    message: str