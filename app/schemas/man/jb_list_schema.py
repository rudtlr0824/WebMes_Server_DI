

from pydantic import BaseModel
from typing import Optional
from typing import List


class JbListItem(BaseModel):
    rn: Optional[int] = 0

    prodOrdNo: Optional[str] = None
    prodOrdSeq: Optional[int] = None
    procLotNo: Optional[str] = None

    itmCd: Optional[str] = None
    itmNm: Optional[str] = None

    routCd: Optional[str] = None
    routNm: Optional[str] = None
    routSeq: Optional[int] = None

    prodClssCd: Optional[str] = None
    prodClssNm: Optional[str] = None

    chnlCd: Optional[str] = None

    makeDt: Optional[str] = None
    makeEndDt: Optional[str] = None
    
    locCd: Optional[str] = None
    locNm: Optional[str] = None
    
    makeUsrId: Optional[str] = None
    makeUsrNm: Optional[str] = None

    itmQty: Optional[float] = None

    eqNo: Optional[str] = None
    eqNm: Optional[str] = None

    moldNo: Optional[str] = None
    moldNm: Optional[str] = None

    routItmCd: Optional[str] = None
    custItmCd: Optional[str] = None

    clzFlg: Optional[str] = None
    n2ndRoutRmk: Optional[str] = None


class JbListResponse(BaseModel):
    rtnCd: Optional[str] = "OK"
    rtnMsg: Optional[str] = ""
    data: List[JbListItem] = []