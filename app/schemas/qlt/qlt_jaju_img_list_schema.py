from pydantic import BaseModel, Field
from typing import List, Optional


class QltJajuImgListRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    custItmCd: str = Field(..., max_length=50)


class QltJajuImgListItem(BaseModel):
    itmCd: Optional[str] = None  # 재공품번
    itmNm: Optional[str] = None  # 품명
    itmCarNm: Optional[str] = None  # 차종
    inspItmImg: Optional[str] = None  # 도면 Base64
    chnlCd: Optional[str] = None
    custItmCd: Optional[str] = None


class QltJajuImgListResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: List[QltJajuImgListItem]