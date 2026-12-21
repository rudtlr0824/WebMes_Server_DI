from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class InaudMastUpdateRequest(BaseModel):
    """
    품목입출고 마스터 수정 요청 스키마

    chnlCd와 수정사용자 ID는 요청에서 받지 않고
    로그인 정보에서 가져온다.
    """

    insrlNo: str = Field(
        ...,
        min_length=1,
        max_length=15,
        description="수불번호",
        examples=["I260803-0001"],
    )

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

    inaudClzDt: datetime | None = Field(
        default=None,
        description="입출고 마감일시",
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


class InaudMastUpdateResponse(BaseModel):
    """
    품목입출고 마스터 수정 응답 스키마
    """

    rtnCd: str = Field(
        ...,
        description="처리 결과 코드",
        examples=["OK"],
    )

    rtnMsg: str = Field(
        ...,
        description="처리 결과 메시지",
        examples=["수정 완료"],
    )

    insrlNo: str = Field(
        ...,
        description="수정한 수불번호",
        examples=["I260803-0001"],
    )

    ioCd: str = Field(
        ...,
        description="입출고 구분코드",
        examples=["I"],
    )