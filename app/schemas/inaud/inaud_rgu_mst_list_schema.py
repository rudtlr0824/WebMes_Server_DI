from pydantic import BaseModel, Field


class InaudRguMstListItem(BaseModel):
    """
    발주 정입고 거래처 목록 한 건
    """

    coNo: str = Field(..., description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")


class InaudRguMstListResponse(BaseModel):
    """
    발주 정입고 거래처 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudRguMstListItem] = Field(
        default_factory=list,
        description="정입고 가능한 가입고 건이 존재하는 거래처 목록",
    )
