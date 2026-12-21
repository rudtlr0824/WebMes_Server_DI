from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnAprvCancelRes(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK', 'rtnMsg': 'Approval undone', 'rtnNo': 'QC261021-0001', 'rtnSeq': '1', 'itmCd': 'PRD-PRS-001', 'rtnQty': '2.00000', 'rtnSt': 'R', 'delInsrlNo': 'I261021-0002', 'delInsrlSeq': '1', 'updUsrId': 'SY', 'updDt': '2026-10-21T18:01:00'}}}
    rtnCd: str = Field(..., description='Result code')
    rtnMsg: str | None = Field(None, description='Result message')
    rtnNo: str = Field(..., description='반품 번호')
    rtnSeq: Decimal = Field(..., description='반품 순번')
    itmCd: str | None = Field(None, description='품목 코드')
    rtnQty: Decimal | None = Field(None, description='반품 수량')
    rtnSt: str = Field(..., description='반품 상태')
    delInsrlNo: str | None = Field(None, description='Deleted RBS receipt number')
    delInsrlSeq: Decimal | None = Field(None, description='Deleted RBS receipt sequence')
    updUsrId: str | None = Field(None, description='수정 사용자 ID')
    updDt: datetime | None = Field(None, description='수정 일시')
