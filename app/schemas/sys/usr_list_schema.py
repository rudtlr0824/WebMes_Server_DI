from pydantic import BaseModel
from typing import List


class UsrListItem(BaseModel):
    grpId: str
    grpNm: str | None
    grpDesc: str | None
    prntGrpId: str | None
    prntGrpNm: str | None
    usrId: str | None
    usrN1stNm: str
    isGroup: str
    deltFlg: str
    chnlCd: str


class UsrListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[UsrListItem]
