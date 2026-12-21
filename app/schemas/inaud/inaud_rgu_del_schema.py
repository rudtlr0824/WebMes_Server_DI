from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class InaudRguDeleteRequest(BaseModel):
    """
    발주 정입고 내역 삭제 요청
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "insrlNo": "I260814-0001",
                "insrlSeq": 1,
                "ordNo": "P260814-0001",
                "ordSeq": 1,
            }
        }
    )

    insrlNo: str = Field(..., min_length=1, max_length=15, description="정입고번호")
    insrlSeq: Decimal = Field(
        ...,
        ge=1,
        le=99999,
        multiple_of=1,
        description="정입고순번",
    )
    ordNo: str = Field(..., min_length=1, max_length=50, description="발주번호")
    ordSeq: Decimal = Field(
        ...,
        ge=1,
        le=99999,
        multiple_of=1,
        description="발주순번",
    )

    @field_validator("insrlNo", "ordNo", mode="before")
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


class InaudRguDeleteResponse(BaseModel):
    """
    발주 정입고 내역 삭제 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    insrlNo: str = Field(..., description="삭제한 정입고번호")
    insrlSeq: Decimal = Field(..., description="삭제한 정입고순번")
    ordNo: str = Field(..., description="삭제한 발주번호")
    ordSeq: Decimal = Field(..., description="삭제한 발주순번")
