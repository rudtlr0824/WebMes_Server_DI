from pydantic import BaseModel


class EqMoldInsertRequest(BaseModel):
    eqNo: str
    moldCd: str
    moldSeq: int


class EqMoldInsertResponse(BaseModel):
    result: int
    message: str