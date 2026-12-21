from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class QltTmpUpdRequest(BaseModel):
    """
    수입검사 품질검사 결과 수정 요청

    채널코드는 로그인 정보에서 가져온다.
    """

    inaudTmpNo: str = Field(..., min_length=1, max_length=20, description="가입고번호")
    inaudTmpSeq: Decimal = Field(..., description="가입고순번")

    mtrlMakeDt: date | None = Field(default=None, description="원자재 제조일자")

    szCd: str | None = Field(default=None, max_length=20, description="규격코드1")
    szCd2: str | None = Field(default=None, max_length=20, description="규격코드2")
    szCd3: str | None = Field(default=None, max_length=20, description="규격코드3")
    szCd4: str | None = Field(default=None, max_length=20, description="규격코드4")
    szCd5: str | None = Field(default=None, max_length=20, description="규격코드5")

    szVal: Decimal | None = Field(default=None, description="규격실측값1")
    szVal2: Decimal | None = Field(default=None, description="규격실측값2")
    szVal3: Decimal | None = Field(default=None, description="규격실측값3")
    szVal4: Decimal | None = Field(default=None, description="규격실측값4")
    szVal5: Decimal | None = Field(default=None, description="규격실측값5")
    
    
    
    

    szInspFlg: str | None = Field(default=None, max_length=20, description="규격검사 여부코드")
    paintThck: str | None = Field(default=None, max_length=20, description="도막두께 여부코드")

    inspDt: date | None = Field(default=None, description="검사일자")
    inspFlg: str | None = Field(default=None, max_length=1, description="검사결과 코드(Y/N/M/Z)")

    itmRmk: str | None = Field(default=None, max_length=500, description="품목 비고")

    badQty: Decimal | None = Field(default=None, description="불량수량")
    gdQty: Decimal | None = Field(default=None, description="양품수량")
    badCd: str | None = Field(default=None, max_length=20, description="불량코드")
    inspCd: str | None = Field(default=None, max_length=10, description="검사구분")
    inspNm: str | None = Field(default=None, max_length=100, description="검사항목")


    @field_validator(
        "szCd",
        "szCd2",
        "szCd3",
        "szCd4",
        "szCd5",
        "szInspFlg",
        "paintThck",
        "inspFlg",
        "itmRmk",
        "badCd",
        "inspCd",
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


class QltTmpUpdResponse(BaseModel):
    """
    수입검사 품질검사 결과 수정 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    inaudTmpNo: str | None = Field(default=None, description="가입고번호")
    inaudTmpSeq: Decimal | None = Field(default=None, description="가입고순번")
