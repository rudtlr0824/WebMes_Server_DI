from decimal import Decimal

from pydantic import BaseModel, Field


class CltStatusSumResponse(BaseModel):
    """월별 채권현황 KPI 단일 객체 응답"""

    totalPrevRmnAmt: Decimal | None = Field(default=None, description='전월말 채권잔액 합계')
    totalSaleAmt: Decimal | None = Field(default=None, description='당기 판매출고 매출액 합계 (부가세 포함), 수주금액과 구분')
    totalCltAmt: Decimal | None = Field(default=None, description='당기 실제 수금액 합계 (누적 수금 및 할인 제외)')
    totalDcAmt: Decimal | None = Field(default=None, description='당기 수금할인액 합계')
    totalRmnAmt: Decimal | None = Field(default=None, description='당월말 출고매출 기준 채권잔액 합계. 음수 허용. DB 계산 결과')
    coCnt: int | None = Field(default=None, description='조회 결과에 포함된 거래처 수')

    model_config = {"json_schema_extra": {"example": {'totalPrevRmnAmt': '0.000', 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': '-6914300.000', 'coCnt': 1}, "examples": [{'totalPrevRmnAmt': '0.000', 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': '-6914300.000', 'coCnt': 1}, {'totalPrevRmnAmt': '2880.000', 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': '-6911420.000', 'coCnt': 2}]}}
