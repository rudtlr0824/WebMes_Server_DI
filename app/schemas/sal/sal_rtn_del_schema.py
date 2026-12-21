from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnDelReq(BaseModel):
    model_config = {'extra': 'forbid', 'json_schema_extra': {'example': {'cancelRsn': '고객 요청 취소'}}}
    cancelRsn: str | None = Field(None, max_length=500, description="취소사유 (생략 가능)", examples=["고객 요청 취소"])


class SalRtnDelRes(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK', 'rtnNo': 'QC261021-0001', 'rtnSeq': 1, 'rtnSt': 'C', 'rtnQty': '1.00000'}}}

    rtnCd: str = Field(..., description="반품 코드")
    rtnMsg: str | None = Field(None, description="반품 메시지")
    rtnNo: str = Field(..., description="반품 번호")
    rtnSeq: int = Field(..., description="반품 순번")
    orgInsrlNo: str | None = Field(None, description="원본 출고 번호")
    orgInsrlSeq: int | None = Field(None, description="원본 출고 순번")
    itmCd: str | None = Field(None, description="품목 코드")
    rtnQty: Decimal | None = Field(None, description="반품 수량")
    rtnSt: str = Field(..., description="반품 상태")
    rtnStNm: str | None = Field(None, description="반품 상태 명칭")
