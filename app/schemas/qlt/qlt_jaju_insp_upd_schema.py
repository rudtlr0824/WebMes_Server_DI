from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


class QltJajuInspUpdRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    inspSeq: Decimal

    inspN1stClssNm: Optional[str] = Field(None, max_length=100)
    inspN2ndClssNm: Optional[str] = Field(None, max_length=200)
    inspN3rdClssNm: Optional[str] = Field(None, max_length=200)
    inspTpCd: str = Field(..., max_length=1)

    inspChrTrueVal: Optional[str] = Field(None, max_length=20)
    inspMinVal: Optional[Decimal] = None
    inspMaxVal: Optional[Decimal] = None
    inspNoTolVal: Optional[Decimal] = None

    inspOrdSeq: Optional[int] = None
    custItmCd: str = Field(..., max_length=50)


class QltJajuInspUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0