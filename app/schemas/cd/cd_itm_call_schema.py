from typing import List, Optional
from pydantic import BaseModel


class CdItmCallItem(BaseModel):
    itmGrpClssCd: Optional[str] = None
    clssDesc: Optional[str] = None
    itmCd: Optional[str] = None
    itmNm: Optional[str] = None
    itmSzNm: Optional[str] = None
    n1stItmGrpCd: Optional[str] = None
    n1stItmGrpNm: Optional[str] = None
    n2ndItmGrpCd: Optional[str] = None
    n2ndItmGrpNm: Optional[str] = None
    deltFlg: Optional[str] = None


class CdItmCallResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[CdItmCallItem]