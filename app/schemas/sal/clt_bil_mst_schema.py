from decimal import Decimal

from pydantic import BaseModel, Field


class CltBilMstItem(BaseModel):
    """수금관리 대상 수주 한 건"""

    rn: int = Field(..., description="순번")
    slRlseNo: str | None = Field(default=None, description="수주번호")
    slRlseDt: str | None = Field(default=None, description="수주일자 (YYYY-MM-DD)")
    coNo: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    supplyAmt: Decimal | None = Field(default=None, description="수주 공급가")
    taxAmt: Decimal | None = Field(default=None, description="수주 부가세")
    slAmt: Decimal | None = Field(default=None, description="수주 총금액")
    cltAmt: Decimal | None = Field(default=None, description="기수금액")
    cltDcAmt: Decimal = Field(default=Decimal("0"), description="수주별 누적 할인액 (NULL은 0)")
    settleAmt: Decimal | None = Field(default=None, description="누적 채권 감소액: 실제 수금액 + 할인액")
    rmnAmt: Decimal | None = Field(default=None, description="미수잔액: 수주금액 - 누적 실제 수금액 - 누적 할인액")
    cltSt: str | None = Field(default=None, description="할인액을 포함한 채권 감소액 기준 수금상태 (DB 결과)")

    model_config = {'json_schema_extra': {'example': {'rn': 1,
                                       'slRlseNo': 'SO202610001',
                                       'slRlseDt': '2026-10-19',
                                       'coNo': 'C0001',
                                       'coNm': '테스트 거래처',
                                       'supplyAmt': '10000000',
                                       'taxAmt': '1000000',
                                       'slAmt': '5000000',
                                       'cltAmt': '4500000',
                                       'rmnAmt': '0',
                                       'cltSt': '수금완료',
                                       'cltDcAmt': '500000',
                                       'settleAmt': '5000000'}}}


class CltBilMstResponse(BaseModel):
    """수금관리 수주 목록 조회 응답"""

    items: list[CltBilMstItem] = Field(default_factory=list, description="수금관리 대상 수주 목록")
