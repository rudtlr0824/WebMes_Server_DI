from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class QltEtcInspUpdRequest(BaseModel):
    """
    기타작업검사 품질검사 결과 수정 요청

    채널코드와 수정자 ID는 로그인 정보에서 가져온다.
    """

    lotDivNo: str = Field(..., min_length=1, max_length=50, description="LOT 분할번호")
    lotDivSeq: int = Field(..., description="LOT 분할순번")

    mtrlMakeDt: date | None = Field(default=None, description="원자재 제조일자")
    inspDt: date | None = Field(default=None, description="검사일자")
    inspFlg: str | None = Field(default=None, max_length=1, description="검사결과 코드(Y/N/Z)")
    inspDesc: str | None = Field(default=None, max_length=500, description="검사 내용")

    prssInspFlg: str | None = Field(default=None, max_length=10, description="공정검사 여부코드")

    badQty: Decimal | None = Field(default=None, description="불량수량")
    gdQty: Decimal | None = Field(default=None, description="양품수량")
    badCd: str | None = Field(default=None, max_length=50, description="불량코드")

    lotNo: str | None = Field(default=None, max_length=50, description="LOT번호")

    @field_validator(
        "inspFlg",
        "inspDesc",
        "prssInspFlg",
        "badCd",
        "lotNo",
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


class QltEtcInspUpdResponse(BaseModel):
    """
    기타작업검사 품질검사 결과 수정 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    lotDivNo: str | None = Field(default=None, description="LOT 분할번호")
    lotDivSeq: int | None = Field(default=None, description="LOT 분할순번")
