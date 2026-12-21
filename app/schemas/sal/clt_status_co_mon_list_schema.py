from decimal import Decimal

from pydantic import BaseModel, Field


class CltStatusCoMonListItem(BaseModel):
    """월별 채권현황 조회 항목. 금액 계산은 DB에서 수행한다."""

    rn: int | None = Field(default=None, description='순번')
    coNo: str | None = Field(default=None, description='거래처코드')
    coNm: str | None = Field(default=None, description='거래처명')
    prevRmnAmt: Decimal | None = Field(default=None, description='전월 말 기준 채권잔액')
    curSaleAmt: Decimal | None = Field(default=None, description='당월 부가세 포함 판매출고 매출액')
    curCltAmt: Decimal | None = Field(default=None, description='당기 실제 수금액')
    curDcAmt: Decimal | None = Field(default=None, description='당기할인액')
    rmnAmt: Decimal | None = Field(default=None, description='당월 말 채권잔액. 누적 출고매출에서 실제 수금과 할인을 차감한 DB 결과. 음수 허용')

    model_config = {"json_schema_extra": {"example": {'rn': 1, 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'prevRmnAmt': '0.000', 'curSaleAmt': '100000.000', 'curCltAmt': '7013000.000', 'curDcAmt': '1300.000', 'rmnAmt': '-6914300.000'}}}


class CltStatusCoMonListResponse(BaseModel):
    items: list[CltStatusCoMonListItem] = Field(default_factory=list, description="조회 결과 목록")

    model_config = {"json_schema_extra": {"example": {"items": [{'rn': 1, 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'prevRmnAmt': '0.000', 'curSaleAmt': '100000.000', 'curCltAmt': '7013000.000', 'curDcAmt': '1300.000', 'rmnAmt': '-6914300.000'}]}}}
