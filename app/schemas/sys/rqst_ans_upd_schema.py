from pydantic import BaseModel


class RqstAnsUpdateRequest(BaseModel):
    ntcAnsDesc: str | None = None


class RqstAnsUpdateResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
