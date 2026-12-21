from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class InaudMastInsertRequest(BaseModel):
    """
    품목 입출고 마스터 추가 요청 스키마

    chnlCd와 로그인 사용자 ID는 요청에서 받지 않고
    로그인 토큰에서 가져온다.
    """

    inaudDt: datetime = Field(
        ...,
        description="입출고일자",
        examples=["2026-08-03T10:00:00"],
    )

    ordTpCd: str | None = Field(
        default=None,
        max_length=10,
        description="주문유형코드",
        examples=["PUR"],
    )

    rqstEmpeId: str | None = Field(
        default=None,
        max_length=50,
        description="요청사원 ID",
        examples=["sy"],
    )

    ioCd: str = Field(
        ...,
        min_length=1,
        max_length=2,
        description="입출고 구분코드: I=품목입고, O=품목출고",
        examples=["I"],
    )

    coCd: str | None = Field(
        default=None,
        max_length=20,
        description="거래처코드",
    )

    xchRt: Decimal | None = Field(
        default=None,
        description="환율",
        examples=[1],
    )

    inaudRmk: str | None = Field(
        default=None,
        max_length=500,
        description="입출고 비고",
    )

    areaCd: str | None = Field(
        default=None,
        max_length=50,
        description="창고 또는 사업장 코드",
        examples=["001"],
    )

    inaudOrgNo: str | None = Field(
        default=None,
        max_length=100,
        description="원수불번호",
    )

    lotNo: str | None = Field(
        default=None,
        max_length=50,
        description="LOT 번호",
    )

    nxtMonCd: str | None = Field(
        default=None,
        max_length=50,
        description="차월코드",
    )

    @field_validator("ioCd")
    @classmethod
    def validate_io_cd(cls, value: str) -> str:
        """
        입출고 구분코드를 대문자로 변환하고 I/O 여부를 검증한다.
        """

        value = value.strip().upper()

        if value not in ("I", "O"):
            raise ValueError(
                "ioCd는 I 또는 O만 입력할 수 있습니다."
            )

        return value

    @field_validator(
        "ordTpCd",
        "rqstEmpeId",
        "coCd",
        "inaudRmk",
        "areaCd",
        "inaudOrgNo",
        "lotNo",
        "nxtMonCd",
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

            if (
                value == ""
                or value.lower() in (
                    "null",
                    "none",
                    "undefined",
                )
            ):
                return None

        return value


class InaudMastInsertResponse(BaseModel):
    """
    품목 입출고 마스터 추가 응답 스키마
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
        examples=["OK"],
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
        examples=["등록 완료"],
    )

    insrlNo: str = Field(
        ...,
        description="생성된 수불번호",
        examples=["I260803-0001"],
    )

    ioCd: str = Field(
        ...,
        description="입출고 구분코드",
        examples=["I"],
    )