from pydantic import BaseModel
from typing import List, Optional
from datetime import date


class QltJajuHisRequest(BaseModel):
    fmDt: date
    toDt: date


class QltJajuHisItem(BaseModel):
    routNm: Optional[str] = None
    itmGrpNm: Optional[str] = None
    itmCd: Optional[str] = None
    itmNm: Optional[str] = None
    itmSzNm: Optional[str] = None

    aFlg: Optional[str] = None
    bFlg: Optional[str] = None
    cFlg: Optional[str] = None
    zFlg: Optional[str] = None

    inspUsrId: Optional[str] = None
    inspUsrNm: Optional[str] = None
    inspDt: Optional[str] = None

    inspStsNm: Optional[str] = None
    inspStsA: Optional[str] = None
    inspStsB: Optional[str] = None
    inspStsC: Optional[str] = None
    inspStsZ: Optional[str] = None

    gbn: Optional[str] = None
    chnlCd: Optional[str] = None
    custItmCd: Optional[str] = None
    inspWrkCd: Optional[str] = None
    
    nextGbn: Optional[str] = None
    nextGbnNm: Optional[str] = None


class QltJajuHisResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[QltJajuHisItem]