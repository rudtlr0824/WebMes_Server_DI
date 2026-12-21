from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudTmpInsertRequest(BaseModel):
    """
    발주 가입고 등록 요청

    채널코드와 등록·수정 사용자 ID는 로그인 정보에서 가져온다.
    """

    areaCd: str = Field(..., min_length=1, max_length=20, description="사업장/영역코드")
    inaudDt: date = Field(..., description="LOT 생성 기준 가입고일자")
    purOrdNo: str = Field(..., min_length=1, max_length=50, description="발주번호")
    purOrdSeq: Decimal = Field(..., description="발주순번")
    coCd: str = Field(..., min_length=1, max_length=20, description="거래처코드")
    locCd: str = Field(..., min_length=1, max_length=20, description="창고코드")
    itmCd: str = Field(..., min_length=1, max_length=20, description="품목코드")
    itmQty: Decimal = Field(..., description="실제 가입고 등록수량")
    purInQty: Decimal = Field(..., description="LOT 생성 함수 전달 수량")
    itmRmk: str | None = Field(default=None, max_length=500, description="가입고 비고")
    coUtPrc: Decimal | None = Field(default=None, description="거래처 단가")
    lotCd: str | None = Field(default=None, max_length=50, description="저장할 LOT 값")

    @field_validator(
        "areaCd",
        "purOrdNo",
        "coCd",
        "locCd",
        "itmCd",
        "itmRmk",
        "lotCd",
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


class InaudTmpInsertResponse(BaseModel):
    """
    발주 가입고 등록 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    chnlCd: str = Field(..., description="채널코드")
    inaudTmpNo: str = Field(..., description="생성된 가입고번호")
    inaudTmpSeq: Decimal = Field(..., description="생성된 가입고순번")
    lotCd: str | None = Field(default=None, description="저장된 LOT 값")
    lotResult: str | None = Field(default=None, description="LOT 생성 함수 반환값")
