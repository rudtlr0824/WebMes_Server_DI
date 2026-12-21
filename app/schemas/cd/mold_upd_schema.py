from pydantic import BaseModel
from typing import Optional


class MoldUpdateRequest(BaseModel):
    gbn: str
    moldNo: str
    moldSeq: int
    moldNm: Optional[str] = None
    moldSz: Optional[str] = None
    itmCd: Optional[str] = None
    moldMakeDt: Optional[str] = None
    moldGrdCd: Optional[str] = None
    gnteShotQty: Optional[float] = 0
    makeCoCd: Optional[str] = None
    useShotQty: Optional[float] = 0
    moldCapaQty: Optional[float] = 0
    prsCd: Optional[str] = None
    prsureVal: Optional[float] = 0
    discrdDt: Optional[str] = None
    discrdRsn: Optional[str] = None
    moldRmk: Optional[str] = None
    deltFlg: str = "N"
    cycTime: Optional[float] = 0
    uomWgt: Optional[float] = 0
    uomRunWgt: Optional[float] = 0


class MoldUpdateResponse(BaseModel):
    result: int
    message: str