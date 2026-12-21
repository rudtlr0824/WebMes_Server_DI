from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator, model_validator


REQUEST_EXAMPLES = {
    "customer": {"summary": "거래처별 전체 조회", "value": {"fmDt": "2026-01-01", "toDt": "2026-12-31", "areaCd": "100", "coNo": "PRS-C001", "selectedRows": None}},
    "allAreas": {"summary": "영업지역 미선택 조회", "value": {"fmDt": "2026-01-01", "toDt": "2026-12-31", "areaCd": None, "coNo": "PRS-C001", "selectedRows": None}},
    "selected": {"summary": "다중 출고지시 행 선택 조회", "value": {"fmDt": "2026-01-01", "toDt": "2026-12-31", "areaCd": "100", "coNo": "PRS-C001", "selectedRows": [{"rlseCmdNo": "DO261020", "rlseCmdSeq": 1}, {"rlseCmdNo": "DO261020", "rlseCmdSeq": 2}]}},
}


class RlseCmdPrintSelectedRow(BaseModel):
    model_config = {"extra": "forbid"}

    rlseCmdNo: str = Field(..., min_length=1, description="출고지시번호")
    rlseCmdSeq: int = Field(..., strict=True, description="출고지시순번")

    @field_validator("rlseCmdNo")
    @classmethod
    def validate_number(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("출고지시번호를 확인해 주세요.")
        return value


class RlseCmdPrintReq(BaseModel):
    model_config = {"extra": "forbid", "json_schema_extra": {"example": REQUEST_EXAMPLES["selected"]["value"]}}

    fmDt: date = Field(..., description="조회 시작일자 (YYYY-MM-DD)")
    toDt: date = Field(..., description="조회 종료일자 (YYYY-MM-DD)")
    areaCd: str | None = Field(default=None, max_length=20, description="영업지역코드. NULL이면 전체")
    coNo: str = Field(..., max_length=20, description="필수 거래처코드")
    selectedRows: list[RlseCmdPrintSelectedRow] | None = Field(default=None, description="출력할 출고지시 행. 누락/NULL이면 전체 조회, 빈 배열은 오류")

    @field_validator("coNo", mode="before")
    @classmethod
    def validate_customer(cls, value):
        if value is None or isinstance(value, str) and not value.strip():
            raise ValueError("거래처를 선택해 주세요.")
        return value.strip() if isinstance(value, str) else value

    @field_validator("selectedRows")
    @classmethod
    def validate_selection(cls, value):
        if value is not None:
            if not value:
                raise ValueError("출력할 출고지시 내역을 선택해 주세요.")
            keys = [(row.rlseCmdNo, row.rlseCmdSeq) for row in value]
            if len(set(keys)) != len(keys):
                raise ValueError("중복 선택된 출고지시 내역이 있습니다.")
        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if self.fmDt > self.toDt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")
        return self


class RlseCmdPrintItem(BaseModel):
    rn: int | None = Field(default=None, description="출력 순번")
    alsNo: str | None = Field(default=None, description="출고지시번호 / 순번 표시")
    rlseCmdNo: str | None = Field(default=None, description="출고지시번호")
    rlseCmdSeq: Decimal | None = Field(default=None, description="출고지시순번")
    slRlseNm: str | None = Field(default=None, description="수주번호 / 순번 표시")
    slRlseNo: str | None = Field(default=None, description="수주번호")
    slRlseSeq: Decimal | None = Field(default=None, description="수주순번")
    slRlseDt: str | None = Field(default=None, description="수주일자 (YYYY-MM-DD)")
    slDueDt: str | None = Field(default=None, description="출고지시일자 (YYYY-MM-DD)")
    knt: int | None = Field(default=None, description="수주일부터 출고지시일까지 일수")
    creDt: str | None = Field(default=None, description="등록일시")
    slCoCd: str | None = Field(default=None, description="실제 거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    coNo: str | None = Field(default=None, description="출력물 수신처 표시 문자열 (거래처코드 아님)")
    hdqtrPstNo: str | None = Field(default=None, description="거래처 우편번호")
    hdqtrAddr: str | None = Field(default=None, description="거래처 주소")
    hdqtrPhnNo: str | None = Field(default=None, description="거래처 전화번호")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목규격")
    uomNm: str | None = Field(default=None, description="단위명")
    slItmQty: Decimal | None = Field(default=None, description="수주수량")
    itmQty: Decimal | None = Field(default=None, description="출고지시수량")
    rmnQty: Decimal | None = Field(default=None, description="잔량")
    slItmPrcVal: Decimal | None = Field(default=None, description="수주 단가")
    itmPrc: Decimal | None = Field(default=None, description="출력 공급가")
    slRtnItmTaxAmt: Decimal | None = Field(default=None, description="출력 부가세")
    itmAmt: Decimal | None = Field(default=None, description="공급가와 부가세 합계")
    itmRmk: str | None = Field(default=None, description="품목 비고")
    chnlCd: str | None = Field(default=None, description="채널코드")


class RlseCmdPrintRes(BaseModel):
    items: list[RlseCmdPrintItem] = Field(default_factory=list, description="거래명세서 발행 데이터")
    model_config = {"json_schema_extra": {"example": {"items": [{"rn": 1, "rlseCmdNo": "DO261020", "rlseCmdSeq": "1", "slCoCd": "PRS-C001", "coNm": "세림오토모텍", "coNo": "세림오토모텍 貴 中", "itmQty": "10.000", "slItmPrcVal": "10000.000", "itmPrc": "100000.000", "slRtnItmTaxAmt": "10000.000", "itmAmt": "110000.000"}]}}}
