from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class QltTmpBadInsRequest(BaseModel):
    """
    수입검사 불량유형 추가 요청

    채널코드와 등록·수정 사용자 ID는 로그인 정보에서 가져온다.
    """

    inspNo: str = Field(..., min_length=1, max_length=20, description="검사번호")
    inspSeq: Decimal = Field(..., description="검사순번")
    badCd: str = Field(..., min_length=1, max_length=20, description="불량코드")
    gbn: str = Field(..., min_length=1, max_length=1, description="구분")
    itmQty: Decimal = Field(..., description="불량수량")
    itmBadRmk: str | None = Field(default=None, max_length=500, description="불량 비고")

    @field_validator("itmBadRmk", mode="before")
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


class QltTmpBadInsResponse(BaseModel):
    """
    수입검사 불량유형 추가 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    inspNo: str | None = Field(default=None, description="검사번호")
    inspSeq: Decimal | None = Field(default=None, description="검사순번")
    badCd: str | None = Field(default=None, description="불량코드")
    gbn: str | None = Field(default=None, description="구분")
