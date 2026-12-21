from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnInsDetail(BaseModel):
    model_config = {"extra": "forbid"}
    orgInsrlNo: str = Field(..., min_length=1, max_length=15, pattern=r".*\S.*", description="원출고번호", examples=["O261020-0001"])
    orgInsrlSeq: int = Field(..., gt=0, le=99999, description="원출고순번", examples=[1])
    rtnQty: Decimal = Field(..., gt=0, max_digits=18, decimal_places=5, description="반품수량 (양수, 소수 5자리)", examples=["1.00001"])
    rtnPrc: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3, description="반품단가. null은 원출고단가 적용", examples=["10000.000"])
    rtnTaxAmt: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=3, description="반품 부가세. null은 0 적용", examples=["0.000"])
    rtnRsnCd: str | None = Field(None, max_length=20, description="반품사유코드 (선택)", examples=[None])
    rtnRsn: str | None = Field(None, max_length=500, description="반품사유 (선택)", examples=["제품 불량"])
    rtnLocCd: str | None = Field(None, max_length=20, description="반품입고창고 (선택)", examples=["100"])
    rtnRmk: str | None = Field(None, max_length=500, description="상세비고 (선택)", examples=["반품 요청"])


class SalRtnInsReq(BaseModel):
    model_config = {'extra': 'forbid', 'json_schema_extra': {'example': {'rtnDt': '2026-10-21', 'areaCd': '100', 'coNo': 'PRS-C001', 'rtnUsrId': 'SY', 'rtnRmk': '반품등록', 'details': [{'orgInsrlNo': 'O261020-0001', 'orgInsrlSeq': 1, 'rtnQty': '1.00000', 'rtnPrc': '10000.000', 'rtnTaxAmt': '0.000', 'rtnRsnCd': None, 'rtnRsn': '제품 불량', 'rtnLocCd': '100', 'rtnRmk': None}]}}}
    rtnDt: date = Field(..., description="반품일자 YYYY-MM-DD", examples=["2026-10-21"])
    areaCd: str = Field(..., min_length=1, max_length=20, pattern=r".*\S.*", description="영업지역코드", examples=["100"])
    coNo: str = Field(..., min_length=1, max_length=50, pattern=r".*\S.*", description="거래처코드", examples=["PRS-C001"])
    rtnUsrId: str | None = Field(None, max_length=20, description="반품담당자", examples=["SY"])
    rtnRmk: str | None = Field(None, max_length=500, description="마스터 비고", examples=["반품등록"])
    details: list[SalRtnInsDetail] = Field(..., min_length=1, description="반품 상세 목록")


class SalRtnInsRes(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rtnCd': 'OK', 'rtnNo': 'QC261021-0001', 'rtnSeq': 1, 'rtnSt': 'R', 'rtnQty': '1.00000'}}}

    rtnCd: str = Field(..., description="반품 코드")
    rtnMsg: str | None = Field(None, description="반품 메시지")
    rtnNo: str = Field(..., description="반품 번호")
    rtnDt: str | None = Field(None, description="반품 일시")
    rtnSeq: int = Field(..., description="반품 순번")
    orgInsrlNo: str | None = Field(None, description="원본 출고 번호")
    orgInsrlSeq: int | None = Field(None, description="원본 출고 순번")
    itmCd: str | None = Field(None, description="품목 코드")
    rtnQty: Decimal | None = Field(None, description="반품 수량")
    rtnSt: str = Field(..., description="반품 상태")
