from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnAprvReq(BaseModel):
    model_config = {"extra": "forbid", "json_schema_extra": {"example": {"inaudDt": "2026-10-21"}}}
    inaudDt: date | None = Field(None, ge=date(1753, 1, 1), description='Receipt date; omitted/null uses DB current datetime', examples=["2026-10-21"])


class SalRtnAprvRes(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK', 'rtnMsg': 'Approved', 'rtnNo': 'QC261021-0001', 'rtnSeq': '1', 'itmCd': 'PRD-PRS-001', 'rtnQty': '2.00000', 'rtnSt': 'A', 'insrlNo': 'I261021-0002', 'insrlSeq': '1', 'locCd': '100', 'lotNo': 'LOT-EXAMPLE', 'aprvUsrId': 'SY', 'aprvDt': '2026-10-21T18:00:00'}}}
    rtnCd: str = Field(..., description='Result code')
    rtnMsg: str | None = Field(None, description='Result message')
    rtnNo: str = Field(..., description='반품 번호')
    rtnSeq: Decimal = Field(..., description='반품 순번')
    itmCd: str | None = Field(None, description='품목 코드')
    rtnQty: Decimal | None = Field(None, description='반품 수량')
    rtnSt: str = Field(..., description='반품 상태')
    insrlNo: str | None = Field(None, description='Created RBS receipt number')
    insrlSeq: Decimal | None = Field(None, description='Created RBS receipt sequence')
    locCd: str | None = Field(None, description='Receipt warehouse code')
    lotNo: str | None = Field(None, description='LOT number')
    aprvUsrId: str | None = Field(None, description='승인 사용자 ID')
    aprvDt: datetime | None = Field(None, description='승인 일시')
