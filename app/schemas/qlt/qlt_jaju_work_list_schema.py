from datetime import date
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel


class QltJajuWorkListRequest(BaseModel):
    fmDt: date
    toDt: date
    barcdVal: Optional[str] = None
    routCd: Optional[str] = None


class QltJajuWorkListItem(BaseModel):
    rn: Optional[int] = None
    chnlCd: Optional[str] = None
    prodOrdNo: Optional[str] = None
    prodOrdSeq: Optional[int] = None
    procLotNo: Optional[str] = None
    routItmCd: Optional[str] = None
    routCd: Optional[str] = None
    routNm: Optional[str] = None
    routSeq: Optional[Decimal] = None
    itmCd: Optional[str] = None
    itmNm: Optional[str] = None
    itmSzNm: Optional[str] = None
    custItmCd: Optional[str] = None
    makeDt: Optional[str] = None
    makeEndDt: Optional[str] = None
    makeUsrId: Optional[str] = None
    makeUsrNm: Optional[str] = None
    locCd: Optional[str] = None
    locNm: Optional[str] = None
    itmQty: Optional[float] = None
    eqNo: Optional[str] = None
    eqNm: Optional[str] = None
    clzFlg: Optional[str] = None
    inspStsA: Optional[str] = None
    inspStsB: Optional[str] = None
    inspStsC: Optional[str] = None
    inspStsZ: Optional[str] = None
    inspStsNm: Optional[str] = None
    nextGbn: Optional[str] = None
    nextGbnNm: Optional[str] = None
    aKnt: Optional[int] = None
    bKnt: Optional[int] = None
    cKnt: Optional[int] = None
    zKnt: Optional[int] = None


class QltJajuWorkListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[QltJajuWorkListItem]
