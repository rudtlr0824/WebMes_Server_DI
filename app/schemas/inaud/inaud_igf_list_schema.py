from decimal import Decimal

from pydantic import BaseModel, Field


class InaudIgfListItem(BaseModel):
    """
    작업지시별 생산불출 내역 한 건
    """

    insrlNo: str = Field(..., description="수불번호")
    insrlSeq: Decimal = Field(..., description="수불 상세 순번")

    inaudCd: str | None = Field(default=None, description="수불유형코드")
    inaudNm: str | None = Field(default=None, description="수불유형명")

    locCd: str | None = Field(default=None, description="창고코드")
    locNm: str | None = Field(default=None, description="창고명")

    coNo: str | None = Field(default=None, description="거래처코드")
    coNm: str | None = Field(default=None, description="거래처명")

    itmCd: str | None = Field(default=None, description="품목코드")
    itmNm: str | None = Field(default=None, description="품목명")
    itmSzNm: str | None = Field(default=None, description="품목 규격명")

    outQty: Decimal | None = Field(default=None, description="생산불출 수량")
    itmWgt: Decimal | None = Field(default=None, description="품목 중량")

    ordNo: str | None = Field(default=None, description="작업지시번호")
    ordSeq: Decimal | None = Field(default=None, description="작업지시 상세 순번")

    purItmRmk: str | None = Field(default=None, description="생산불출 품목 비고")

    inaudPrc: Decimal | None = Field(default=None, description="입출고 단가")
    inaudAmt: Decimal | None = Field(default=None, description="입출고 금액")

    clzFlg: str | None = Field(default=None, description="품목 마감 여부")
    itmLocNm: str | None = Field(default=None, description="품목 창고 위치명")

    rn: int = Field(..., description="화면 표시용 순번")
    mdQty: Decimal | None = Field(default=None, description="관리단위 환산 수량")

    inaudDt: str | None = Field(default=None, description="생산불출 등록일자")
    n1stItmGrpNm: str | None = Field(default=None, description="품목 대그룹명")
    mtrlNmNm: str | None = Field(default=None, description="자재명 또는 차종명")


class InaudIgfListResponse(BaseModel):
    """
    작업지시별 생산불출 내역 조회 응답
    """

    rtnCd: str = Field(..., description="처리 결과 코드")
    rtnMsg: str = Field(..., description="처리 결과 메시지")
    data: list[InaudIgfListItem] = Field(
        default_factory=list,
        description="작업지시별 생산불출 내역",
    )
