from decimal import Decimal

from pydantic import BaseModel, Field


class InaudLotPreTrckProdListItem(BaseModel):
    """
    LOT 정추적 작업지시 내역 한 건
    """

    chnlCd: str = Field(..., description="채널코드")
    lotDivNo: str = Field(..., description="작업지시번호")
    lotDivSeq: int = Field(..., description="작업지시순번")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="규격")
    lotDivQty: Decimal | None = Field(default=None, description="작업지시수량")
    lotDivRmk: str | None = Field(default=None, description="작업지시비고")
    prodOrdNo: str | None = Field(
        default=None,
        description="생산/작업 관련 원수주번호",
    )
    ordNo: str | None = Field(default=None, description="수주번호")
    ordSeq: int | None = Field(default=None, description="수주순번")


class InaudLotPreTrckProdListResponse(BaseModel):
    """
    LOT 정추적 작업지시 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudLotPreTrckProdListItem] = Field(
        default_factory=list,
        description="선택한 수주번호의 작업지시 내역",
    )
