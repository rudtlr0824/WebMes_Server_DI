from pydantic import BaseModel
from typing import Optional


class ItmGrpDtlListResponse(BaseModel):
    itmGrpCd: str
    itmGrpNm: Optional[str] = None
    itmGrpClssCd: Optional[str] = None
    itmGrpClssNm: Optional[str] = None
    prntItmGrpCd: Optional[str] = None
    deltFlg: Optional[str] = None
    itmGrpRpNm: Optional[str] = None
    chnlCd: str

    class Config:
        from_attributes = True