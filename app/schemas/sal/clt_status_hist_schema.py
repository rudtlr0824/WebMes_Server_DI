from decimal import Decimal

from pydantic import BaseModel, Field


class CltStatusHistItem(BaseModel):
    """월별 채권현황 조회 항목. 금액 계산은 DB에서 수행한다."""

    rn: int | None = Field(default=None, description='순번')
    slRlseNo: str | None = Field(default=None, description='수주번호')
    slRlseDt: str | None = Field(default=None, description='수주일자 (YYYY-MM-DD)')
    cltBilNo: str | None = Field(default=None, description='수금번호')
    areaCd: str | None = Field(default=None, description='영업지역')
    cltBilDt: str | None = Field(default=None, description='수금일자 (YYYY-MM-DD)')
    coNo: str | None = Field(default=None, description='거래처코드')
    coNm: str | None = Field(default=None, description='거래처명')
    cltCd: str | None = Field(default=None, description='수금방법')
    cltBilCd: str | None = Field(default=None, description='입금정보')
    bankAcctCd: str | None = Field(default=None, description='은행계좌 코드')
    bankAcctNm: str | None = Field(default=None, description='계좌정보')
    cltUsrNm: str | None = Field(default=None, description='수금담당자')
    mstCltAmt: Decimal | None = Field(default=None, description='수금번호 전체 수금액')
    cltDcRt: Decimal | None = Field(default=None, description='할인율')
    mstCltDcAmt: Decimal | None = Field(default=None, description='수금번호 전체 할인액')
    mstSettleAmt: Decimal | None = Field(default=None, description='수금번호 전체 채권 감소액')
    lossFlg: str | None = Field(default=None, description='차손처리 Y/N')
    cltBilSeq: Decimal | None = Field(default=None, description='수금 상세 순번')
    cltAmt: Decimal | None = Field(default=None, description='선택한 수주에 적용된 실제 수금액 (마스터 전체 금액 및 할인 제외)')
    cltDcAmt: Decimal | None = Field(default=None, description='선택한 수주에 적용된 할인액')
    settleAmt: Decimal | None = Field(default=None, description='선택한 수주 채권 감소액 (실제 수금 + 할인), DB 계산 결과')
    cltRmk: str | None = Field(default=None, description='수금 상세 비고')
    bilRmk: str | None = Field(default=None, description='수금 마스터 비고')
    creUsrId: str | None = Field(default=None, description='등록자')
    creDt: str | None = Field(default=None, description='등록일시 (YYYY-MM-DD HH:MM:SS)')
    updUsrId: str | None = Field(default=None, description='수정자')
    updDt: str | None = Field(default=None, description='수정일시 (YYYY-MM-DD HH:MM:SS)')

    model_config = {"json_schema_extra": {"example": {'rn': 1, 'slRlseNo': 'S261007-0002', 'slRlseDt': '2026-10-07', 'cltBilNo': 'AP261019-0001', 'areaCd': '100', 'cltBilDt': '2026-10-19', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'cltCd': None, 'bankAcctCd': None, 'bankAcctNm': None, 'cltUsrNm': 'SY', 'mstCltAmt': '3000000', 'cltBilSeq': '1', 'cltAmt': '1000000', 'cltRmk': '1차 수금', 'bilRmk': '10월 수금', 'creUsrId': 'SY', 'creDt': '2026-10-19 17:30:00', 'updUsrId': 'SY', 'updDt': '2026-10-19 17:30:00', 'cltBilCd': 'CASH', 'cltDcRt': '10.000', 'mstCltDcAmt': '300000.000', 'mstSettleAmt': '3300000.000', 'lossFlg': 'N', 'cltDcAmt': '100000.000', 'settleAmt': '1100000.000'}}}


class CltStatusHistResponse(BaseModel):
    items: list[CltStatusHistItem] = Field(default_factory=list, description="조회 결과 목록")

    model_config = {"json_schema_extra": {"example": {"items": [{'rn': 1, 'slRlseNo': 'S261007-0002', 'slRlseDt': '2026-10-07', 'cltBilNo': 'AP261019-0001', 'areaCd': '100', 'cltBilDt': '2026-10-19', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'cltCd': None, 'bankAcctCd': None, 'bankAcctNm': None, 'cltUsrNm': 'SY', 'mstCltAmt': '3000000', 'cltBilSeq': '1', 'cltAmt': '1000000', 'cltRmk': '1차 수금', 'bilRmk': '10월 수금', 'creUsrId': 'SY', 'creDt': '2026-10-19 17:30:00', 'updUsrId': 'SY', 'updDt': '2026-10-19 17:30:00', 'cltBilCd': 'CASH', 'cltDcRt': '10.000', 'mstCltDcAmt': '300000.000', 'mstSettleAmt': '3300000.000', 'lossFlg': 'N', 'cltDcAmt': '100000.000', 'settleAmt': '1100000.000'}]}}}
