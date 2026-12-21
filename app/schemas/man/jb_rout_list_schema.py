from pydantic import BaseModel
from typing import List, Optional


class JbRoutItem(BaseModel):
    rn: int
    prodOrdNo: str
    gbn: str
    procLotNo: str
    routCd: str
    routNm: str
    routSeq: int
    prodClssCd: str
    prodClssNm: str
    chnlCd: str
    clzFlg: str
    routItmCd: str
    n1stItmGrpNm: str


class JbRoutListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[JbRoutItem]


class JbRoutListRequest(BaseModel):
    prodOrdNo: str 
    procLotNo: Optional[str] = None