from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnUpdReq(BaseModel):
    model_config = {'extra': 'forbid', 'json_schema_extra': {'example': {'rtnQty': '1.00000', 'rtnRsn': '제품 불량', 'rtnRmk': ''}}}
    rtnQty: Decimal = Field(..., gt=0, max_digits=18, decimal_places=5, description="반품수량 (양수, 소수 5자리)", examples=["1.00001"])
    rtnPrc: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3, description="반품단가. null은 기존값 유지", examples=["10000.000"])
    rtnTaxAmt: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3, description="반품 부가세. null은 기존값 유지", examples=["0.000"])
    rtnRsnCd: str | None = Field(None, max_length=20, description="반품사유코드. null 유지, 빈 문자열 삭제", examples=[None])
    rtnRsn: str | None = Field(None, max_length=500, description="반품사유. null 유지, 빈 문자열 삭제", examples=["제품 불량"])
    rtnLocCd: str | None = Field(None, max_length=20, description="반품입고창고. null 유지, 빈 문자열 삭제", examples=["100"])
    rtnRmk: str | None = Field(None, max_length=500, description="상세비고. null 유지, 빈 문자열 삭제", examples=["반품 요청"])


class SalRtnUpdRes(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK', 'rtnNo': 'QC261021-0001', 'rtnSeq': 1, 'rtnSt': 'R', 'rtnQty': '1.00000'}}}

    rtnCd: str = Field(..., description="반품 코드")
    rtnMsg: str | None = Field(None, description="반품 메시지")
    rtnNo: str = Field(..., description="반품 번호")
    rtnSeq: int = Field(..., description="반품 순번")
    orgInsrlNo: str | None = Field(None, description="원본 출고 번호")
    orgInsrlSeq: int | None = Field(None, description="원본 출고 순번")
    itmCd: str | None = Field(None, description="품목 코드")
    rtnQty: Decimal | None = Field(None, description="반품 수량")
    rtnPrc: Decimal | None = Field(None, description="반품 단가")
    rtnSupplyAmt: Decimal | None = Field(None, description="반품 공급가 금액")
    rtnTaxAmt: Decimal | None = Field(None, description="반품 부가세 금액")
    rtnAmt: Decimal | None = Field(None, description="반품 금액")
    rtnRsnCd: str | None = Field(None, description="반품 사유 코드")
    rtnRsn: str | None = Field(None, description="반품 사유")
    rtnLocCd: str | None = Field(None, description="반품 창고 코드")
    rtnRmk: str | None = Field(None, description="반품 비고")
    rtnSt: str = Field(..., description="반품 상태")
