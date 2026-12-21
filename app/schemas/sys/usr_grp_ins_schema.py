from pydantic import BaseModel


class UsrGrpInsRequest(BaseModel):
    prntGrpId: str | None = None
    grpNm: str | None = None
    grpDesc: str | None = None
    grpTpCd: str | None = None
    grpRollId: str | None = None


class UsrGrpInsResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
