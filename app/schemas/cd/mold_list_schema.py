from pydantic import BaseModel
from typing import List, Optional


class MoldItem(BaseModel):
    rn: int
    chnlCd: str
    moldNo: str
    moldSeq: int
    gbn: str
    moldNm: Optional[str]
    moldSz: Optional[str]
    itmCd: Optional[str]
    itmNm: Optional[str]
    moldMakeDt: Optional[str]
    moldGrdCd: Optional[str]
    gnteShotQty: Optional[int]
    makeCoCd: Optional[str]
    makeCoNm: Optional[str]
    useShotQty: Optional[int]
    moldCapaQty: Optional[int]
    cycTime: Optional[float]
    prsCd: Optional[str]
    prsNm: Optional[str]
    prsureVal: Optional[float]
    discrdDt: Optional[str]
    discrdRsn: Optional[str]
    moldRmk: Optional[str]
    deltFlg: Optional[str]
    uomWgt: Optional[float]
    uomRunWgt: Optional[float]


class MoldListResponse(BaseModel):
    result: int
    message: str
    data: List[MoldItem]