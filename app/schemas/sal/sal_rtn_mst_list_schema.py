from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class SalRtnMstListItem(BaseModel):
    model_config = {'json_schema_extra': {'example': {'rn': 1, 'rtnNo': 'QC261021-0002', 'rtnDt': '2026-10-21', 'areaCd': '100', 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'rtnUsrId': 'SY', 'rtnRmk': '반품취소 기능 테스트', 'dtlCnt': 1, 'waitCnt': 0, 'aprvCnt': 0, 'cancelCnt': 1, 'rtnQty': '1.00000', 'waitQty': '0.00000', 'aprvQty': '0.00000', 'rtnSupplyAmt': '10000.000', 'rtnTaxAmt': '0.000', 'rtnAmt': '10000.000', 'rtnSt': 'C', 'rtnStNm': '신청취소', 'creUsrId': 'SY', 'creDt': '2026-10-21T17:59:14.197000', 'updUsrId': 'SY', 'updDt': '2026-10-21T17:59:14.197000'}}}

    rn: int | None = Field(default=None, description="행 번호")
    rtnNo: str | None = Field(default=None, description="반품 번호")
    rtnDt: str | None = Field(default=None, description="반품 일시")
    areaCd: str | None = Field(default=None, description="영업지역 코드")
    coNo: str | None = Field(default=None, description="거래처 번호")
    coNm: str | None = Field(default=None, description="거래처 명칭")
    rtnUsrId: str | None = Field(default=None, description="반품 사용자 ID")
    rtnRmk: str | None = Field(default=None, description="반품 비고")
    dtlCnt: int | None = Field(default=None, description="상세 건수")
    waitCnt: int | None = Field(default=None, description="승인대기 건수")
    aprvCnt: int | None = Field(default=None, description="승인 건수")
    cancelCnt: int | None = Field(default=None, description="취소 건수")
    rtnQty: Decimal | None = Field(default=None, description="반품 수량")
    waitQty: Decimal | None = Field(default=None, description="승인대기 수량")
    aprvQty: Decimal | None = Field(default=None, description="승인 수량")
    rtnSupplyAmt: Decimal | None = Field(default=None, description="반품 공급가 금액")
    rtnTaxAmt: Decimal | None = Field(default=None, description="반품 부가세 금액")
    rtnAmt: Decimal | None = Field(default=None, description="반품 금액")
    rtnSt: str | None = Field(default=None, description="반품 상태")
    rtnStNm: str | None = Field(default=None, description="반품 상태 명칭")
    creUsrId: str | None = Field(default=None, description="등록 사용자 ID")
    creDt: datetime | None = Field(default=None, description="등록 일시")
    updUsrId: str | None = Field(default=None, description="수정 사용자 ID")
    updDt: datetime | None = Field(default=None, description="수정 일시")
