from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudIgfUpdateRequest(BaseModel):
    """
    생산불출 수정 요청

    채널코드, 수불번호, 상세 순번과 수정사용자 ID는 요청 Body에서 받지 않는다.
    """

    inaudDt: datetime | None = Field(default=None, description="생산불출일자")
    coCd: str | None = Field(default=None, max_length=50, description="마스터 거래처코드")
    inaudClzDt: datetime | None = Field(default=None, description="입출고 마감일시")
    inaudRmk: str | None = Field(default=None, max_length=500, description="생산불출 비고")

    itmCd: str | None = Field(default=None, max_length=50, description="품목코드")
    inaudQty: Decimal | None = Field(default=None, description="생산불출 수량")
    locCd: str = Field(..., min_length=1, max_length=20, description="재고 위치코드")
    coNo: str | None = Field(default=None, max_length=50, description="상세 거래처코드")
    inaudPrc: Decimal | None = Field(default=None, description="입출고 단가")
    inaudAmt: Decimal | None = Field(default=None, description="입출고 금액")
    routCd: str | None = Field(default=None, max_length=50, description="공정코드")
    altrItmCd: str | None = Field(default=None, max_length=50, description="대체 품목코드")
    clzFlg: str | None = Field(default=None, max_length=1, description="마감 여부")
    inaudFlg: str | None = Field(default=None, max_length=1, description="입출고 상태 구분값")

    @field_validator(
        "coCd",
        "inaudRmk",
        "itmCd",
        "coNo",
        "routCd",
        "altrItmCd",
        "clzFlg",
        "inaudFlg",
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


class InaudIgfUpdateResponse(BaseModel):
    """
    생산불출 수정 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    insrlNo: str = Field(..., description="수정한 생산불출번호")
    insrlSeq: Decimal = Field(..., description="수정한 생산불출 상세 순번")
