from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudRguInsertRequest(BaseModel):
    """
    발주 정입고 등록 요청

    채널코드와 등록·수정 사용자 ID는 로그인 정보에서 가져온다.
    """

    inaudDt: datetime = Field(..., description="정입고일자")
    inaudRmk: str | None = Field(default=None, max_length=500, description="정입고 비고")
    coNo: str = Field(..., min_length=1, max_length=50, description="거래처코드")
    ordTpCd: str | None = Field(
        default=None,
        max_length=3,
        description="주문/수불 관련 구분코드",
    )
    locCd: str = Field(..., min_length=1, max_length=20, description="입고 창고코드")
    itmCd: str = Field(..., min_length=1, max_length=50, description="품목코드")
    inaudQty: Decimal = Field(..., description="정입고수량")
    ordNo: str = Field(..., min_length=1, max_length=50, description="발주번호")
    ordSeq: Decimal = Field(..., description="발주순번")
    inaudPrc: Decimal | None = Field(default=None, description="정입고 단가")
    inaudAmt: Decimal | None = Field(default=None, description="정입고 금액")
    prvOrdNo: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="원본 가입고번호",
    )
    prvOrdSeq: int = Field(..., description="원본 가입고순번")

    @field_validator(
        "inaudRmk",
        "coNo",
        "ordTpCd",
        "locCd",
        "itmCd",
        "ordNo",
        "prvOrdNo",
        mode="before",
    )
    @classmethod
    def normalize_string(cls, value):
        """
        문자열 앞뒤 공백을 제거하고 빈 문자열과 문자열형 null을 None으로 변환한다.
        """

        if value is None:
            return None

        if isinstance(value, str):
            value = value.strip()

            if value == "" or value.lower() in ("null", "none", "undefined"):
                return None

        return value


class InaudRguInsertResponse(BaseModel):
    """
    발주 정입고 등록 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    chnlCd: str = Field(..., description="채널코드")
    insrlNo: str = Field(..., description="생성된 정입고번호")
    insrlSeq: Decimal = Field(..., description="생성된 정입고 상세 순번")
