from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class CltBilInsDetail(BaseModel):
    model_config = {"extra": "forbid"}

    slRlseNo: str = Field(..., min_length=1, description="선택한 수주번호")
    cltAmt: Decimal = Field(..., gt=0, max_digits=18, decimal_places=3, description="금회 실제 수금액 (NUMERIC(18,3), 0 초과). 할인액은 포함하지 않으며 DB가 할인율로 계산")
    cltRmk: str | None = Field(default=None, description="수주별 디테일 비고")

    @field_validator("cltAmt")
    @classmethod
    def validate_amount_scale(cls, value: Decimal) -> Decimal:
        if value.as_tuple().exponent < -3:
            raise ValueError("수금액은 소수점 최대 3자리까지 입력할 수 있습니다.")
        return value

    @field_validator("slRlseNo")
    @classmethod
    def validate_order_number(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("수주번호는 필수입니다.")
        return value


class CltBilInsReq(BaseModel):
    areaCd: str = Field(..., min_length=1, max_length=20, description="영업지역코드")
    cltBilDt: date = Field(..., description="수금일자 (YYYY-MM-DD)")
    cltCoCd: str = Field(..., min_length=1, max_length=20, description="거래처코드")
    cltCd: str | None = Field(default=None, max_length=10, description="수금방법 코드")
    cltBilCd: str | None = Field(default=None, max_length=10, description="입금정보 코드. 기존 수금방법 cltCd와 별도 항목")
    cltDcRt: Decimal = Field(default=Decimal("0"), ge=0, le=100, decimal_places=3, description="이번 실제 수금액에 적용할 할인율 (0~100, 소수 3자리). 할인액은 DB에서 계산")
    lossFlg: Literal["Y", "N"] = Field(default="N", description="차손처리 여부. 금액 계산에는 영향 없음. 생략/null은 N")
    bankAcctCd: str | None = Field(default=None, max_length=20, description="입금계좌 코드")
    bankAcctNm: str | None = Field(default=None, max_length=100, description="계좌정보/입금정보 옆 입력값 (cltCd, cltBilCd와 별도 항목)")
    cltUsrNm: str | None = Field(default=None, max_length=50, description="담당자명")
    bilRmk: str | None = Field(default=None, max_length=100, description="수금 마스터 비고")
    details: list[CltBilInsDetail] = Field(..., min_length=1, description="수주별 수금 적용 내역")

    model_config = {'extra': 'forbid',
     'json_schema_extra': {'example': {'areaCd': '100',
                                       'cltBilDt': '2026-10-19',
                                       'cltCoCd': 'PRS-C001',
                                       'cltCd': None,
                                       'bankAcctCd': None,
                                       'bankAcctNm': None,
                                       'cltUsrNm': 'SY',
                                       'bilRmk': '세림오토모텍 10월 수금',
                                       'details': [{'slRlseNo': 'S261007-0002',
                                                    'cltAmt': 1000000,
                                                    'cltRmk': '1차 수금'},
                                                   {'slRlseNo': 'S261007-0012',
                                                    'cltAmt': 2000000,
                                                    'cltRmk': '잔금 일부 수금'}],
                                       'cltBilCd': None,
                                       'cltDcRt': 10,
                                       'lossFlg': 'N'},
                           'examples': [{'areaCd': '100',
                                         'cltBilDt': '2026-10-19',
                                         'cltCoCd': 'PRS-C001',
                                         'cltCd': None,
                                         'bankAcctCd': None,
                                         'bankAcctNm': None,
                                         'cltUsrNm': 'SY',
                                         'bilRmk': '세림오토모텍 10월 수금',
                                         'details': [{'slRlseNo': 'S261007-0002',
                                                      'cltAmt': 1000000,
                                                      'cltRmk': '1차 수금'},
                                                     {'slRlseNo': 'S261007-0012',
                                                      'cltAmt': 2000000,
                                                      'cltRmk': '잔금 일부 수금'}],
                                         'cltBilCd': None,
                                         'cltDcRt': 0,
                                         'lossFlg': 'N'},
                                        {'areaCd': '100',
                                         'cltBilDt': '2026-10-19',
                                         'cltCoCd': 'PRS-C001',
                                         'cltCd': None,
                                         'bankAcctCd': None,
                                         'bankAcctNm': None,
                                         'cltUsrNm': 'SY',
                                         'bilRmk': '세림오토모텍 10월 수금',
                                         'details': [{'slRlseNo': 'S261007-0002',
                                                      'cltAmt': 1000000,
                                                      'cltRmk': '1차 수금'},
                                                     {'slRlseNo': 'S261007-0012',
                                                      'cltAmt': 2000000,
                                                      'cltRmk': '잔금 일부 수금'}],
                                         'cltBilCd': None,
                                         'cltDcRt': 10,
                                         'lossFlg': 'N'},
                                        {'areaCd': '100',
                                         'cltBilDt': '2026-10-19',
                                         'cltCoCd': 'PRS-C001',
                                         'cltCd': None,
                                         'bankAcctCd': None,
                                         'bankAcctNm': None,
                                         'cltUsrNm': 'SY',
                                         'bilRmk': '세림오토모텍 10월 수금',
                                         'details': [{'slRlseNo': 'S261007-0002',
                                                      'cltAmt': 1000000,
                                                      'cltRmk': '1차 수금'},
                                                     {'slRlseNo': 'S261007-0012',
                                                      'cltAmt': 2000000,
                                                      'cltRmk': '잔금 일부 수금'}],
                                         'cltBilCd': None,
                                         'cltDcRt': 10,
                                         'lossFlg': 'Y'}]}}

    @field_validator("lossFlg", mode="before")
    @classmethod
    def default_loss_flag(cls, value):
        return "N" if value is None else value

    @field_validator("cltDcRt")
    @classmethod
    def validate_discount_scale(cls, value: Decimal) -> Decimal:
        if value.as_tuple().exponent < -3:
            raise ValueError("할인율은 소수점 최대 3자리까지 입력할 수 있습니다.")
        return value

    @field_validator("areaCd", "cltCoCd")
    @classmethod
    def validate_required_code(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("필수 코드는 공백일 수 없습니다.")
        return value

    @field_validator("details")
    @classmethod
    def validate_unique_orders(cls, value: list[CltBilInsDetail]) -> list[CltBilInsDetail]:
        numbers = [detail.slRlseNo for detail in value]
        if len(set(numbers)) != len(numbers):
            raise ValueError("같은 수주번호를 중복 등록할 수 없습니다.")
        return value


class CltBilInsRes(BaseModel):
    cltBilCd: str | None = Field(default=None, description="입금정보 코드")
    cltDcRt: Decimal | None = Field(default=None, description="DB가 적용한 할인율")
    cltDcAmt: Decimal = Field(default=Decimal("0"), description="DB가 계산한 총 할인액 (NULL은 0)")
    settleAmt: Decimal | None = Field(default=None, description="채권 감소액: 실제 수금액 + 할인액")
    lossFlg: str | None = Field(default=None, description="차손처리 여부 (Y/N)")
    rtnCd: str = Field(..., description="처리 결과")
    cltBilNo: str = Field(..., min_length=1, description="DB에서 자동 생성된 수금번호")
    chnlCd: str = Field(..., description="채널코드")
    areaCd: str = Field(..., description="영업지역코드")
    cltCoCd: str = Field(..., description="거래처코드")
    cltAmt: Decimal = Field(..., description="DB가 계산한 마스터 총수금액")
    dtlCnt: int = Field(..., description="등록한 수주 수")

    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK',
                                       'cltBilNo': 'AP261019-0001',
                                       'chnlCd': 'C250915-SY',
                                       'areaCd': '100',
                                       'cltCoCd': 'PRS-C001',
                                       'cltAmt': '3000000',
                                       'dtlCnt': 2,
                                       'cltBilCd': 'BANK',
                                       'cltDcRt': '10',
                                       'cltDcAmt': '300000',
                                       'settleAmt': '3300000',
                                       'lossFlg': 'N'}}}
