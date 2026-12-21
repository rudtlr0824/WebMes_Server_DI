from decimal import Decimal

from pydantic import BaseModel, Field


class CltStatusListItem(BaseModel):
    """월별 채권현황 조회 항목. 금액 계산은 DB에서 수행한다."""

    rn: int | None = Field(default=None, description='순번')
    slRlseNo: str | None = Field(default=None, description='수주번호')
    slRlseDt: str | None = Field(default=None, description='수주일자 (YYYY-MM-DD)')
    areaCd: str | None = Field(default=None, description='영업지역')
    coNo: str | None = Field(default=None, description='거래처코드')
    coNm: str | None = Field(default=None, description='거래처명')
    slUsrId: str | None = Field(default=None, description='수주담당자')
    supplyAmt: Decimal | None = Field(default=None, description='수주 공급가액')
    taxAmt: Decimal | None = Field(default=None, description='수주 부가세')
    slAmt: Decimal | None = Field(default=None, description='원래 수주 전체 금액. 실제 출고매출과 구분')
    prevRmnAmt: Decimal | None = Field(default=None, description='전월 말 기준 채권잔액')
    prevSaleAmt: Decimal | None = Field(default=None, description='전월까지 누적 출고매출')
    curSaleAmt: Decimal | None = Field(default=None, description='당월 부가세 포함 판매출고 매출액')
    totalSaleAmt: Decimal | None = Field(default=None, description='조회월 말일까지 누적 실제 판매출고 매출액 (부가세 포함)')
    prevCltAmt: Decimal | None = Field(default=None, description='전월까지 누적 실제 수금')
    prevDcAmt: Decimal | None = Field(default=None, description='전월까지 누적 할인')
    curCltAmt: Decimal | None = Field(default=None, description='당기 실제 수금')
    curDcAmt: Decimal | None = Field(default=None, description='당기 할인')
    cltAmt: Decimal | None = Field(default=None, description='조회월 말일까지 누적 실제 수금액 (할인 제외)')
    cltDcAmt: Decimal | None = Field(default=None, description='조회월 말일까지 누적 할인액')
    settleAmt: Decimal | None = Field(default=None, description='누적 채권 감소액 (실제 수금액 + 할인액), DB 계산 결과')
    rmnAmt: Decimal | None = Field(default=None, description='당월 말 채권잔액. 누적 출고매출에서 실제 수금과 할인을 차감한 DB 결과. 음수 허용')
    lastCltDt: str | None = Field(default=None, description='최근 수금일')
    cltCnt: int | None = Field(default=None, description='수금 건수')
    cltSt: str | None = Field(default=None, description='수금상태 코드')
    cltStNm: str | None = Field(default=None, description='수금상태명')
    slRmk: str | None = Field(default=None, description='수주 비고')

    model_config = {"json_schema_extra": {"example": {'rn': 1, 'slRlseNo': 'S261007-0002', 'slRlseDt': '2026-10-07', 'areaCd': '100', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'slUsrId': 'SY', 'supplyAmt': '28000000', 'taxAmt': '3150000', 'slAmt': '31150000', 'cltAmt': '70000.000', 'rmnAmt': '38700.000', 'lastCltDt': '2026-10-19', 'cltCnt': 1, 'cltSt': 'P', 'cltStNm': '부분수금', 'slRmk': None, 'prevRmnAmt': '10000.000', 'prevSaleAmt': '10000.000', 'curSaleAmt': '100000.000', 'totalSaleAmt': '110000.000', 'prevCltAmt': '0.000', 'prevDcAmt': '0.000', 'curCltAmt': '70000.000', 'curDcAmt': '1300.000', 'cltDcAmt': '1300.000', 'settleAmt': '71300.000'}}}


class CltStatusListResponse(BaseModel):
    items: list[CltStatusListItem] = Field(default_factory=list, description="조회 결과 목록")

    model_config = {"json_schema_extra": {"example": {"items": [{'rn': 1, 'slRlseNo': 'S261007-0002', 'slRlseDt': '2026-10-07', 'areaCd': '100', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'slUsrId': 'SY', 'supplyAmt': '28000000', 'taxAmt': '3150000', 'slAmt': '31150000', 'cltAmt': '70000.000', 'rmnAmt': '38700.000', 'lastCltDt': '2026-10-19', 'cltCnt': 1, 'cltSt': 'P', 'cltStNm': '부분수금', 'slRmk': None, 'prevRmnAmt': '10000.000', 'prevSaleAmt': '10000.000', 'curSaleAmt': '100000.000', 'totalSaleAmt': '110000.000', 'prevCltAmt': '0.000', 'prevDcAmt': '0.000', 'curCltAmt': '70000.000', 'curDcAmt': '1300.000', 'cltDcAmt': '1300.000', 'settleAmt': '71300.000'}]}}}
