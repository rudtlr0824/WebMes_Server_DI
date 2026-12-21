from pydantic import BaseModel


class RqstUpdateRequest(BaseModel):
    titDesc: str
    subjDesc: str
    ntcStsCd: str | None = None
    ntcAnsDesc: str | None = None


class RqstUpdateResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
