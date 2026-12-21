from decimal import Decimal

from pydantic import BaseModel, Field


class QltOutInspListItem(BaseModel):
    """
    출하검사 목록 한 건
    """

    slRlseNo: str | None = Field(default=None, description="출하지시번호 / 순번")
    coNm: str | None = Field(default=None, description="거래처명")
    lotDivNo: str = Field(..., description="작업지시번호")
    lotDivSeq: int = Field(..., description="작업지시 순번")
    lotDivRmk: str | None = Field(default=None, description="작업지시번호 / 순번")
    slItmCd: str | None = Field(default=None, description="출하 품목코드")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    inspDt: str | None = Field(default=None, description="검사일자")
    mtrlMakeDt: str | None = Field(default=None, description="원자재 제조일자")
    uomNm: str | None = Field(default=None, description="단위명")
    slItmQty: Decimal | None = Field(default=None, description="출하지시수량")
    lotDivQty: Decimal | None = Field(default=None, description="작업지시수량")
    prodGdQty: Decimal | None = Field(default=None, description="생산 양품수량")
    gdQty: Decimal | None = Field(default=None, description="양품수량")
    badQty: Decimal | None = Field(default=None, description="불량수량")
    prssInspFlg: str | None = Field(default=None, description="공정검사 여부명")
    inspFlg: str | None = Field(default=None, description="검사결과 코드(Y/N/Z)")
    gbn: str | None = Field(default=None, description="검사결과 구분명")
    lotNo: str | None = Field(default=None, description="LOT번호")
    inspDesc: str | None = Field(default=None, description="검사 내용")


class QltOutInspListResponse(BaseModel):
    """
    출하검사 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltOutInspListItem] = Field(
        default_factory=list,
        description="출하검사 목록",
    )
