from pydantic import BaseModel
from datetime import datetime


class UsrInsRequest(BaseModel):
    usrId: str
    usrPwd: str
    usrN1stNm: str
    usrLstNm: str | None = None
    grpId: str
    phnNo: str | None = None
    cellPhnNo: str | None = None
    emlId: str | None = None
    addr: str | None = None
    dtlAddr: str | None = None
    deltFlg: str = "N"
    empeNo: str | None = None
    resdntRgstNo: str | None = None
    ofcPsnCd: str | None = None
    joinCoDt: datetime | None = None
    resgnCoDt: datetime | None = None
    lastOrdNo: int | None = None
    usrImg: str | None = None   # base64
    sgnNm: str | None = None
    tmPayFlg: str = "N"
    tmPayAmt: float | None = 0
    empLocCd: str | None = None


class UsrInsResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
