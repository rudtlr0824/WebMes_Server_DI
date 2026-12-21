from decimal import Decimal

from pydantic import BaseModel, Field


class QltEtcInspListItem(BaseModel):
    """
    기타작업검사 목록 한 건
    """

    lotDivNo: str = Field(..., description="LOT 분할번호")
    lotDivSeq: Decimal = Field(..., description="LOT 분할순번")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    inspDt: str | None = Field(default=None, description="검사일자")
    mtrlMakeDt: str | None = Field(default=None, description="원자재 제조일자")
    uomNm: str | None = Field(default=None, description="단위명")
    lotDivQty: Decimal | None = Field(default=None, description="LOT 분할수량")
    prodGdQty: Decimal | None = Field(default=None, description="생산 양품수량")
    gdQty: Decimal | None = Field(default=None, description="양품수량")
    badQty: Decimal | None = Field(default=None, description="불량수량")
    prssInspFlg: str | None = Field(default=None, description="공정검사 여부명")
    inspFlg: str | None = Field(default=None, description="검사결과 코드(Y/N/Z)")
    gbn: str | None = Field(default=None, description="검사결과 구분명")
    lotNo: str | None = Field(default=None, description="LOT번호")
    inspDesc: str | None = Field(default=None, description="검사 내용")
    szCd: str | None = Field(default=None, description="규격코드1")
    szCd2: str | None = Field(default=None, description="규격코드2")
    szCd3: str | None = Field(default=None, description="규격코드3")
    szCd4: str | None = Field(default=None, description="규격코드4")
    szCd5: str | None = Field(default=None, description="규격코드5")
    szVal: Decimal | None = Field(default=None, description="규격실측값1")
    szVal2: Decimal | None = Field(default=None, description="규격실측값2")
    szVal3: Decimal | None = Field(default=None, description="규격실측값3")
    szVal4: Decimal | None = Field(default=None, description="규격실측값4")
    szVal5: Decimal | None = Field(default=None, description="규격실측값5")


class QltEtcInspListResponse(BaseModel):
    """
    기타작업검사 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltEtcInspListItem] = Field(
        default_factory=list,
        description="기타작업검사 목록",
    )
