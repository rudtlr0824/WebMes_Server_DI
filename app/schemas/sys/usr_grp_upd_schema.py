from pydantic import BaseModel
from typing import Optional


class UsrGrpUpdateRequest(BaseModel):
    grpId: str
    prntGrpId: Optional[str] = None
    grpNm: str
    grpDesc: Optional[str] = None
    grpTpCd: Optional[str] = None
    grpRollId: Optional[str] = None


class UsrGrpUpdateResponse(BaseModel):
    message: str