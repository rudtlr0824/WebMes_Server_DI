from pydantic import BaseModel, Field


class InaudMastDeleteRequest(BaseModel):
    """
    품목입출고 마스터 삭제 요청 스키마

    chnlCd와 로그인 사용자 ID는 요청에서 받지 않고
    로그인 정보에서 가져온다.
    """

    insrlNo: str = Field(
        ...,
        min_length=1,
        max_length=15,
        description="삭제할 수불번호",
        examples=["I260803-0001"],
    )


class InaudMastDeleteResponse(BaseModel):
    """
    품목입출고 마스터 삭제 응답 스키마
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
        examples=["OK"],
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
        examples=["삭제 완료"],
    )

    insrlNo: str = Field(
        ...,
        description="삭제한 수불번호",
        examples=["I260803-0001"],
    )