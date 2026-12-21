from decimal import Decimal

from pydantic import BaseModel, Field


class InaudDtlDeleteRequest(BaseModel):
    """
    품목입출고 상세 삭제 요청

    CHNL_CD와 사용자 ID는 로그인 정보에서 가져온다.
    """

    insrlNo: str = Field(
        ...,
        min_length=1,
        max_length=15,
        description="삭제할 수불번호",
        examples=["I260804-0001"],
    )

    insrlSeq: Decimal = Field(
        ...,
        gt=0,
        description="삭제할 수불 상세 순번",
        examples=[1],
    )


class InaudDtlDeleteResponse(BaseModel):
    """
    품목입출고 상세 삭제 응답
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
        examples=["I260804-0001"],
    )

    insrlSeq: Decimal = Field(
        ...,
        description="삭제한 수불 상세 순번",
        examples=[1],
    )