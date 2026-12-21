from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from decimal import Decimal


class QltJajuUpdRequest(BaseModel):
    itmCd: str = Field(..., max_length=25)
    inspSeq: Decimal
    gbn: str = Field(..., max_length=20)
    inspDt: date

    inspSelfVal: Optional[Decimal] = None
    inspSelfVal2: Optional[Decimal] = None
    inspSelfVal3: Optional[Decimal] = None
    inspSelfVal4: Optional[Decimal] = None
    inspSelfVal5: Optional[Decimal] = None

    okFlg: Optional[str] = Field(None, max_length=20)
    okFlg2: Optional[str] = Field(None, max_length=20)
    okFlg3: Optional[str] = Field(None, max_length=20)
    okFlg4: Optional[str] = Field(None, max_length=20)
    okFlg5: Optional[str] = Field(None, max_length=20)

    cfmFlg: Optional[str] = Field(None, max_length=1)
    cfmFlg2: Optional[str] = Field(None, max_length=1)
    cfmFlg3: Optional[str] = Field(None, max_length=1)
    cfmFlg4: Optional[str] = Field(None, max_length=1)
    cfmFlg5: Optional[str] = Field(None, max_length=1)

    inspSelfDt: date
    custItmCd: str = Field(..., max_length=50)


class QltJajuUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    rowCount: int = 0