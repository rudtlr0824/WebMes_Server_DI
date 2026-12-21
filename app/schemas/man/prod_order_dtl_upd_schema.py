from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProdOrderDtlUpdRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "lot_div_no": "WO-20261009-001",
                "lot_div_seq": 1,
                "itm_cd": "ITEM-001",
                "lot_div_qty": 100,
                "mm_rmk": "납기 일정 조정",
                "make_end_dt": "2026-10-20",
                "prod_pln_dt": "2026-10-15",
                "dyNgtFlg": "D",
                "wrk_man_cd": "SY",
            }
        },
    )

    lot_div_no: str = Field(
        ...,
        description="LOT 분할번호(작업지시번호)",
        max_length=50,
    )
    lot_div_seq: int = Field(..., description="LOT 분할순번", ge=1)
    itm_cd: str = Field(
        ...,
        description="현재 품목코드(라우팅 보호를 위해 기존 품목과 동일해야 함)",
        max_length=50,
    )
    lot_div_qty: float = Field(..., description="작업지시수량", gt=0)
    mm_rmk: Optional[str] = Field(None, description="비고", max_length=500)
    make_end_dt: str = Field(..., description="제조완료예정일 YYYY-MM-DD")
    prod_pln_dt: str = Field(..., description="생산계획일 YYYY-MM-DD")
    dy_ngt_flg: Optional[Literal["D", "N"]] = Field(
        None,
        alias="dyNgtFlg",
        description="주야간구분(D: 주간, N: 야간, 미입력 시 기존 값 유지)",
    )
    wrk_man_cd: str = Field(..., description="작업담당자", max_length=20)


class ProdOrderDtlUpdResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "rtn_cd": "1",
                "rtn_msg": "수정 처리되었습니다.",
                "lot_div_no": "WO-20261009-001",
                "lot_div_seq": 1,
            }
        }
    )

    rtn_cd: str = Field(..., description="처리결과코드(1: 성공, 0: 실패)")
    rtn_msg: str = Field(..., description="처리결과메시지")
    lot_div_no: Optional[str] = Field(None, description="LOT 분할번호")
    lot_div_seq: Optional[int] = Field(None, description="LOT 분할순번")
