from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class CltBilListItem(BaseModel):
    """수금번호별 수금 내역 한 건"""

    rn: int = Field(..., description="목록 순번")
    cltBilNo: str | None = Field(default=None, description="수금번호")
    cltBilDt: date | None = Field(default=None, description="수금일자 (YYYY-MM-DD)")
    areaCd: str | None = Field(default=None, description="영업지역")
    coNo: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    cltCd: str | None = Field(default=None, description="수금방법코드")
    cltBilCd: str | None = Field(default=None, description="입금정보 코드 (cltCd와 별도 항목)")
    cltDcRt: Decimal | None = Field(default=None, description="할인율")
    cltDcAmt: Decimal = Field(default=Decimal("0"), description="마스터 할인액 (NULL은 0)")
    lossFlg: str | None = Field(default=None, description="차손처리 여부 (Y/N)")
    settleAmt: Decimal | None = Field(default=None, description="채권 감소액: 실제 수금액 + 할인액")
    dtlDcAmt: Decimal = Field(default=Decimal("0"), description="디테일 할인액 합계 (NULL은 0)")
    bankAcctCd: str | None = Field(default=None, description="입금계좌코드")
    bankAcctNm: str | None = Field(default=None, description="입금계좌명")
    cltUsrNm: str | None = Field(default=None, description="담당자명")
    cltAmt: Decimal | None = Field(default=None, description="마스터 수금금액")
    dtlCnt: int | None = Field(default=None, description="수주 적용 건수")
    dtlCltAmt: Decimal | None = Field(default=None, description="DB가 집계한 디테일 수금액 합계")
    bilRmk: str | None = Field(default=None, description="마스터 비고")
    creUsrId: str | None = Field(default=None, description="등록자")
    creDt: datetime | None = Field(default=None, description="등록일시 (ISO 8601)")
    updUsrId: str | None = Field(default=None, description="수정자")
    updDt: datetime | None = Field(default=None, description="수정일시 (ISO 8601)")


class CltBilListResponse(BaseModel):
    items: list[CltBilListItem] = Field(default_factory=list, description="수금번호당 1행인 수금 내역 목록")

    model_config = {'json_schema_extra': {'example': {'items': [{'rn': 1,
                                                  'cltBilNo': 'AP261019-0001',
                                                  'cltBilDt': '2026-10-19',
                                                  'areaCd': '100',
                                                  'coNo': 'PRS-C001',
                                                  'coNm': '세림오토모텍',
                                                  'cltCd': None,
                                                  'bankAcctCd': None,
                                                  'bankAcctNm': None,
                                                  'cltUsrNm': 'SY',
                                                  'cltAmt': '3000000',
                                                  'dtlCnt': 2,
                                                  'dtlCltAmt': '3000000',
                                                  'bilRmk': '세림오토모텍 10월 수금',
                                                  'creUsrId': 'SY',
                                                  'creDt': '2026-10-19T17:30:00',
                                                  'updUsrId': 'SY',
                                                  'updDt': '2026-10-19T17:30:00',
                                                  'cltBilCd': 'BANK',
                                                  'cltDcRt': '10',
                                                  'cltDcAmt': '300000',
                                                  'dtlDcAmt': '300000',
                                                  'settleAmt': '3300000',
                                                  'lossFlg': 'N'}]}}}
