from decimal import Decimal

from pydantic import BaseModel, Field


class InaudOutHistItem(BaseModel):
    """
    출고현황 한 건
    """

    rn: int = Field(..., description="순번")
    coNm: str | None = Field(default=None, description="거래처명")
    prodLocNm: str | None = Field(default=None, description="창고명")
    inaudNm: str | None = Field(default=None, description="수불유형명")
    inaudDt: str | None = Field(default=None, description="출고일자")
    insrlNo: str | None = Field(default=None, description="출고번호 및 순번")
    mtrlNmNm: str | None = Field(default=None, description="품목군명")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    n2ndItmGrpNm: str | None = Field(default=None, description="품목 중그룹명")
    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    inaudQty: Decimal | None = Field(default=None, description="출고 수량")
    uomNm: str | None = Field(default=None, description="단위명")
    inaudRmk: str | None = Field(default=None, description="출고 비고")
    chnlCd: str = Field(..., description="채널코드")
    lotNo: str | None = Field(default=None, description="LOT 번호")


class InaudOutHistResponse(BaseModel):
    """
    출고현황 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudOutHistItem] = Field(
        default_factory=list,
        description="출고 처리된 수불 내역",
    )
