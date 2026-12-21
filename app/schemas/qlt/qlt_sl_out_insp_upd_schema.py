from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class QltSlOutInspUpdRequest(BaseModel):
    """
    출하검사 품질검사 결과 수정 요청

    채널코드와 수정자 ID는 로그인 정보에서 가져온다.
    """

    slRlseNo: str = Field(..., min_length=1, max_length=50, description="출하번호")
    slRlseSeq: int = Field(..., description="출하순번")

    inspDt: date | None = Field(default=None, description="검사일자")
    inspFlg: str | None = Field(default=None, max_length=1, description="검사결과 코드(Y/N)")
    inspQty: Decimal | None = Field(default=None, description="검사수량")
    itmRmk: str | None = Field(default=None, max_length=500, description="품목 비고")

    @field_validator(
        "inspFlg",
        "itmRmk",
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


class QltSlOutInspUpdResponse(BaseModel):
    """
    출하검사 품질검사 결과 수정 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    slRlseNo: str | None = Field(default=None, description="출하번호")
    slRlseSeq: int | None = Field(default=None, description="출하순번")
