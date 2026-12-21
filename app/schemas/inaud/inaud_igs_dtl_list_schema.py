from decimal import Decimal

from pydantic import BaseModel, Field


class InaudIgsDtlListItem(BaseModel):
    """
    판매등록 품목 목록 한 건
    """

    slRlseNo: str = Field(..., description="수주번호")
    slRlseSeq: Decimal = Field(..., description="수주 상세 순번")
    slRlseNm: str | None = Field(default=None, description="수주 표시명")
    slItmCd: str | None = Field(default=None, description="수주 품목코드")
    itmCd: str = Field(..., description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")
    itmGrpClssNm: str | None = Field(default=None, description="품목 그룹 분류명")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="자재명 또는 차종명")
    uomNm: str | None = Field(default=None, description="단위명")
    slItmQty: Decimal | None = Field(default=None, description="수주 품목 수량")
    itmQty: Decimal | None = Field(default=None, description="판매등록 가능 수량")
    rmnQty: Decimal | None = Field(default=None, description="잔여 수량")
    slItmPrcVal: Decimal = Field(..., description="수주 품목 단가")
    slItmPrcDcRt: Decimal = Field(..., description="수주 품목 단가 할인율")
    itmPrc: Decimal | None = Field(default=None, description="품목 공급가액")
    slRtnItmTaxAmt: Decimal | None = Field(default=None, description="수주 품목 부가세액")
    itmAmt: Decimal | None = Field(default=None, description="품목 합계금액")
    slItmRmk: str | None = Field(default=None, description="수주 품목 비고")
    chnlCd: str = Field(..., description="채널코드")
    prodNoFlg: str | None = Field(default=None, description="생산번호 여부")
    prodGdQty: Decimal = Field(..., description="생산 양품 수량")


class InaudIgsDtlListResponse(BaseModel):
    """
    판매등록 품목 목록 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudIgsDtlListItem] = Field(
        default_factory=list,
        description="판매등록 대상 품목 목록",
    )
