from pydantic import BaseModel


class UsrDtlResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: dict
