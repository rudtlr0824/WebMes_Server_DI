from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudIgsInsertRequest(BaseModel):
    """
    판매등록 실행 요청

    채널코드와 등록·수정 사용자 ID는 로그인 정보에서 가져온다.
    """

    slRlseDt: datetime | None = Field(default=None, description="수주/판매 일자")
    slRlseNo: str = Field(..., min_length=1, max_length=50, description="수주번호")
    slRlseSeq: int = Field(..., description="수주순번")
    itmQty: Decimal | None = Field(default=None, description="판매등록수량")
    slItmPrcVal: Decimal | None = Field(default=None, description="품목단가")
    itmAmt: Decimal | None = Field(default=None, description="판매금액")
    slItmRmk: str | None = Field(default=None, max_length=500, description="비고")
    lotNo: str | None = Field(default=None, max_length=50, description="LOT 번호")

    @field_validator(
        "slRlseNo",
        "slItmRmk",
        "lotNo",
        mode="before",
    )
    @classmethod
    def normalize_string(cls, value):
        """
        문자열 앞뒤 공백을 제거하고 선택값의 빈 문자열은 None으로 변환한다.
        """

        if value is None:
            return None

        if isinstance(value, str):
            value = value.strip()

            if value == "" or value.lower() in ("null", "none", "undefined"):
                return None

        return value


class InaudIgsInsertResponse(BaseModel):
    """
    판매등록 실행 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    chnlCd: str = Field(..., description="채널코드")
    rlseCmdNo: str = Field(..., description="생성된 판매등록번호")
    rlseCmdSeq: Decimal = Field(..., description="생성된 판매등록순번")
    rValue: int = Field(..., description="판매출고 수불이력 프로시저 반환값")
