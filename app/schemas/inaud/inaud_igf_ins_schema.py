from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudIgfInsertRequest(BaseModel):
    """
    생산불출 추가 요청

    채널코드와 등록·수정 사용자 ID는 로그인 정보에서 가져온다.
    """

    areaCd: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="창고 또는 사업장 코드",
    )
    inaudDt: datetime = Field(..., description="생산불출일자")
    rqstEmpeId: str | None = Field(default=None, max_length=20, description="요청사원 ID")
    inaudRmk: str | None = Field(default=None, max_length=500, description="생산불출 비고")
    coNo: str | None = Field(default=None, max_length=50, description="거래처코드")

    locCd: str = Field(..., min_length=1, max_length=20, description="재고 위치코드")
    itmCd: str | None = Field(default=None, max_length=50, description="품목코드")
    inaudQty: Decimal | None = Field(default=None, description="생산불출 수량")
    ordNo: str | None = Field(default=None, max_length=50, description="작업지시번호")
    ordSeq: Decimal | None = Field(default=None, description="작업지시순번")

    impItmPrc: Decimal | None = Field(default=None, description="입고 품목 단가")
    impItmAmt: Decimal | None = Field(default=None, description="입고 품목 금액")

    routCd: str | None = Field(default=None, max_length=50, description="공정코드")
    altrItmCd: str | None = Field(default=None, max_length=50, description="대체 품목코드")
    lotNo: str | None = Field(default=None, max_length=50, description="LOT 번호")
    inspNo: str | None = Field(default=None, max_length=50, description="검사번호")
    lotDivNo: str | None = Field(default=None, max_length=20, description="LOT 분할번호")

    @field_validator(
        "rqstEmpeId",
        "inaudRmk",
        "coNo",
        "itmCd",
        "ordNo",
        "routCd",
        "altrItmCd",
        "lotNo",
        "inspNo",
        "lotDivNo",
        mode="before",
    )
    @classmethod
    def empty_string_to_none(cls, value):
        """
        빈 문자열과 문자열 null을 None으로 변환한다.
        """

        if value is None:
            return None

        if isinstance(value, str):
            value = value.strip()

            if value == "" or value.lower() in ("null", "none", "undefined"):
                return None

        return value


class InaudIgfInsertResponse(BaseModel):
    """
    생산불출 추가 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    insrlNo: str = Field(..., description="생성된 생산불출번호")
    insrlSeq: Decimal = Field(..., description="생성된 생산불출 상세 순번")
