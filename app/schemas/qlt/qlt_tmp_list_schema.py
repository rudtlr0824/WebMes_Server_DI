from decimal import Decimal

from pydantic import BaseModel, Field


class QltTmpListItem(BaseModel):
    """
    수입검사 목록 한 건
    """

    inaudTmpNo: str = Field(..., description="가입고 임시번호")
    inaudTmpSeq: Decimal = Field(..., description="가입고 임시 순번")
    chnlCd: str = Field(..., description="채널코드")
    coCd: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")
    inaudDt: str | None = Field(default=None, description="가입고일자")
    purOrdNo: str | None = Field(default=None, description="발주번호")
    purOrdSeq: Decimal | None = Field(default=None, description="발주 상세 순번")
    purOrdNm: str | None = Field(default=None, description="발주번호 및 순번")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    uomNm: str | None = Field(default=None, description="단위명")
    itmQty: Decimal | None = Field(default=None, description="입고수량")
    szInspFlg: str | None = Field(default=None, description="규격검사 여부명")
    paintThck: str | None = Field(default=None, description="도막두께 여부명")
    inspDt: str | None = Field(default=None, description="검사일자")
    gbn: str | None = Field(default=None, description="검사결과 구분명")
    itmRmk: str | None = Field(default=None, description="품목 비고")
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
    mtrlMakeDt: str | None = Field(default=None, description="원자재 제조일자")
    inspFlg: str | None = Field(default=None, description="검사결과 코드(Y/N/M/Z)")
    slRlseNo: str | None = Field(default=None, description="출하지시번호")
    slCoCd: str | None = Field(default=None, description="출하거래처코드")
    slCoNm: str | None = Field(default=None, description="출하거래처명")
    inspCd: str | None = Field(default=None, description="검사구분")
    inspNm: str | None = Field(default=None, description="검사구분명")
    lotNo: str | None = Field(default=None, description="LOT번호")
    badQty: Decimal | None = Field(default=None, description="불량수량")
    gdQty: Decimal | None = Field(default=None, description="양품수량")
    inspQty: Decimal | None = Field(default=None, description="검사수량")


class QltTmpListResponse(BaseModel):
    """
    수입검사 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[QltTmpListItem] = Field(
        default_factory=list,
        description="수입검사 목록",
    )
