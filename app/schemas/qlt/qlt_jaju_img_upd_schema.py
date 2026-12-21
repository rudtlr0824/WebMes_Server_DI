from pydantic import BaseModel, Field
from typing import Optional


class QltJajuImgUpdRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    itmNm: Optional[str] = Field(None, max_length=500)
    itmCarNm: Optional[str] = Field(None, max_length=500)
    inspItmImg: Optional[str] = None  # Base64 문자열
    custItmCd: str = Field(..., max_length=50)


class QltJajuImgUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0