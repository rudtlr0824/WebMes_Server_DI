from decimal import Decimal

from pydantic import BaseModel, Field


class InaudStkDtlListItem(BaseModel):
    """
    현재고 수불내역 상세 한 건
    """

    inaudDt: str | None = Field(default=None, description="수불일자")
    inaudCd: str | None = Field(default=None, description="수불코드")
    inaudNm: str | None = Field(default=None, description="수불유형")
    befQty: Decimal = Field(..., description="전월이월수량")
    inQty: Decimal | None = Field(default=None, description="입고수량")
    outQty: Decimal | None = Field(default=None, description="출고수량")
    locCd: str | None = Field(default=None, description="창고코드")
    locNm: str | None = Field(default=None, description="창고명")
    coNo: str | None = Field(default=None, description="거래처코드")
    stkQty: int = Field(..., description="재고수량")
    coNm: str | None = Field(default=None, description="거래처명")
    inaudRmk: str | None = Field(default=None, description="비고")


class InaudStkDtlListResponse(BaseModel):
    """
    현재고 수불내역 상세 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudStkDtlListItem] = Field(
        default_factory=list,
        description="전월이월 및 품목별 수불내역",
    )
