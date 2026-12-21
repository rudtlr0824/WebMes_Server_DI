from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class InaudStkMonClzRequest(BaseModel):
    """
    월재고 마감처리 요청

    채널코드는 로그인 정보에서 가져온다.
    """

    fmDt: str = Field(
        ...,
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="마감 년월 (YYYYMM)",
        examples=["202608"],
    )

    @field_validator("fmDt", mode="before")
    @classmethod
    def validate_fm_dt(cls, value):
        """
        마감 년월을 YYYYMM 형식으로 정규화하고 유효한 월인지 확인한다.
        """

        if isinstance(value, str):
            value = value.strip()

        if not value or not isinstance(value, str):
            raise ValueError("마감 년월은 필수입니다.")

        if len(value) != 6 or not value.isdigit():
            raise ValueError("마감 년월은 YYYYMM 형식이어야 합니다.")

        try:
            datetime.strptime(value, "%Y%m")
        except ValueError as exc:
            raise ValueError("유효한 마감 년월을 입력해 주세요.") from exc

        return value


class InaudStkMonClzResponse(BaseModel):
    """
    월재고 마감처리 응답
    """

    rValue: int = Field(..., description="기존 월재고 마감 프로시저 반환값")
    fmDt: str = Field(..., description="마감 년월")
    chnlCd: str = Field(..., description="채널코드")
