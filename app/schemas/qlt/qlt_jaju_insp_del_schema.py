from pydantic import BaseModel, Field
from decimal import Decimal


class QltJajuInspDelRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    inspSeq: Decimal
    custItmCd: str = Field(..., max_length=50)
    inspTpCd: str = Field(..., max_length=1)


class QltJajuInspDelResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0