from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class CltBilDtlItem(BaseModel):
    cltDcAmt: Decimal = Field(default=Decimal("0"), description="수주별 금회 할인액 (NULL은 0)")
    settleAmt: Decimal | None = Field(default=None, description="수주별 채권 감소액: 실제 수금액 + 할인액")
    totalDcAmt: Decimal = Field(default=Decimal("0"), description="수주별 누적 할인액 (NULL은 0)")
    otherDcAmt: Decimal = Field(default=Decimal("0"), description="현재 수금번호를 제외한 누적 할인액 (NULL은 0)")
    totalSettleAmt: Decimal | None = Field(default=None, description="누적 실제 수금액 + 누적 할인액")
    rn: int | None = Field(default=None, description="조회 순번")
    cltBilSeq: Decimal | None = Field(default=None, description="수금 디테일 순번")
    slRlseNo: str | None = Field(default=None, description="수주번호")
    slRlseDt: date | None = Field(default=None, description="수주일자 (YYYY-MM-DD)")
    supplyAmt: Decimal | None = Field(default=None, description="수주 공급가")
    taxAmt: Decimal | None = Field(default=None, description="수주 부가세")
    slAmt: Decimal | None = Field(default=None, description="수주 총금액")
    cltAmt: Decimal | None = Field(default=None, description="해당 수금 건의 적용금액 (수정 초기값)")
    cltRmk: str | None = Field(default=None, description="수주별 디테일 비고")
    totalCltAmt: Decimal | None = Field(default=None, description="해당 수주의 전체 누적 수금액")
    otherCltAmt: Decimal | None = Field(default=None, description="현재 수금번호를 제외한 누적 수금액")
    rmnAmt: Decimal | None = Field(default=None, description="현재 미수잔액: 수주금액 - 누적 실제 수금액 - 누적 할인액")
    maxEditAmt: Decimal | None = Field(default=None, description="수금액 + 할인액으로 정리 가능한 최대 채권금액: 수주금액 - 다른 수금액 - 다른 할인액")


class CltBilDtlMaster(BaseModel):
    cltBilCd: str | None = Field(default=None, description="입금정보 코드 (cltCd와 별도 항목)")
    cltDcRt: Decimal | None = Field(default=None, description="할인율")
    mstCltDcAmt: Decimal = Field(default=Decimal("0"), description="수금번호 전체 할인액 (NULL은 0)")
    lossFlg: str | None = Field(default=None, description="차손처리 여부 (금액 계산에 영향 없음)")
    mstSettleAmt: Decimal | None = Field(default=None, description="전체 실제 수금액 + 할인액")
    cltBilNo: str = Field(..., description="수금번호")
    cltBilDt: date | None = Field(default=None, description="수금일자 (YYYY-MM-DD)")
    areaCd: str | None = Field(default=None, description="영업지역")
    coNo: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    cltCd: str | None = Field(default=None, description="수금방법코드")
    bankAcctCd: str | None = Field(default=None, description="입금계좌코드")
    bankAcctNm: str | None = Field(default=None, description="입금계좌명")
    cltUsrNm: str | None = Field(default=None, description="담당자명")
    mstCltAmt: Decimal | None = Field(default=None, description="마스터 총수금액")
    bilRmk: str | None = Field(default=None, description="마스터 비고")
    creUsrId: str | None = Field(default=None, description="등록자")
    creDt: datetime | None = Field(default=None, description="등록일시 (ISO 8601)")
    updUsrId: str | None = Field(default=None, description="수정자")
    updDt: datetime | None = Field(default=None, description="수정일시 (ISO 8601)")


class CltBilDtlResponse(CltBilDtlMaster):
    details: list[CltBilDtlItem] = Field(default_factory=list, description="수주별 수금 디테일. 수정 시 최종 전체 목록을 전달해야 합니다.")

    model_config = {'json_schema_extra': {'example': {'cltBilNo': 'AP261019-0001',
                                       'cltBilDt': '2026-10-19',
                                       'areaCd': '100',
                                       'coNo': 'PRS-C001',
                                       'coNm': '세림오토모텍',
                                       'cltCd': None,
                                       'bankAcctCd': None,
                                       'bankAcctNm': None,
                                       'cltUsrNm': 'SY',
                                       'mstCltAmt': '3000000',
                                       'bilRmk': '세림오토모텍 10월 수금',
                                       'creUsrId': 'SY',
                                       'creDt': '2026-10-19T17:30:00',
                                       'updUsrId': 'SY',
                                       'updDt': '2026-10-19T17:30:00',
                                       'details': [{'rn': 1,
                                                    'cltBilSeq': '1',
                                                    'slRlseNo': 'S261007-0002',
                                                    'slRlseDt': '2026-10-07',
                                                    'supplyAmt': '28000000',
                                                    'taxAmt': '3150000',
                                                    'slAmt': '31150000',
                                                    'cltAmt': '1000000',
                                                    'cltRmk': '1차 수금',
                                                    'totalCltAmt': '1000000',
                                                    'otherCltAmt': '0',
                                                    'rmnAmt': '30050000',
                                                    'maxEditAmt': '31150000',
                                                    'cltDcAmt': '100000',
                                                    'settleAmt': '1100000',
                                                    'totalDcAmt': '100000',
                                                    'otherDcAmt': '0',
                                                    'totalSettleAmt': '1100000'},
                                                   {'rn': 2,
                                                    'cltBilSeq': '2',
                                                    'slRlseNo': 'S261007-0012',
                                                    'slRlseDt': '2026-10-07',
                                                    'supplyAmt': '12000000',
                                                    'taxAmt': '1392600',
                                                    'slAmt': '13392600',
                                                    'cltAmt': '2000000',
                                                    'cltRmk': '잔금 일부 수금',
                                                    'totalCltAmt': '2000000',
                                                    'otherCltAmt': '0',
                                                    'rmnAmt': '11192600',
                                                    'maxEditAmt': '13392600',
                                                    'cltDcAmt': '200000',
                                                    'settleAmt': '2200000',
                                                    'totalDcAmt': '200000',
                                                    'otherDcAmt': '0',
                                                    'totalSettleAmt': '2200000'}],
                                       'cltBilCd': 'BANK',
                                       'cltDcRt': '10',
                                       'mstCltDcAmt': '300000',
                                       'mstSettleAmt': '3300000',
                                       'lossFlg': 'N'}}}
