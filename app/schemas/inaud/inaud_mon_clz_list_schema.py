from decimal import Decimal

from pydantic import BaseModel, Field


class InaudMonClzListItem(BaseModel):
    """
    월재고마감 품목 한 건
    """

    rn: int = Field(..., description="순번/원본 고정값")
    areaCd: str = Field(..., description="사업장/영역코드")
    itmGrpClssNm: str | None = Field(default=None, description="품목분류명")
    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="규격")
    befQty: Decimal = Field(..., description="전월이월수량")
    befPrc: Decimal | None = Field(default=None, description="전월이월단가")
    befAmt: Decimal = Field(..., description="전월이월금액")
    inQty: Decimal = Field(..., description="입고수량")
    inPrc: Decimal | None = Field(default=None, description="입고단가")
    inAmt: Decimal = Field(..., description="입고금액")
    ieQty: Decimal = Field(..., description="입고기타수량")
    iePrc: Decimal | None = Field(default=None, description="입고기타단가")
    ieAmt: Decimal = Field(..., description="입고기타금액")
    outQty: Decimal = Field(..., description="출고수량")
    outPrc: Decimal | None = Field(default=None, description="출고단가")
    outAmt: Decimal = Field(..., description="출고금액")
    oeQty: Decimal = Field(..., description="출고기타수량")
    oePrc: Decimal | None = Field(default=None, description="출고기타단가")
    oeAmt: Decimal = Field(..., description="출고기타금액")
    stkQty: Decimal | None = Field(default=None, description="현재고수량")
    stkPrc: Decimal | None = Field(default=None, description="현재고단가")
    stkAmt: Decimal | None = Field(default=None, description="현재고금액")


class InaudMonClzListResponse(BaseModel):
    """
    월재고마감 리스트 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudMonClzListItem] = Field(
        default_factory=list,
        description="품목별 월재고마감 목록",
    )
