from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProdOrderDtlDelRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "lot_div_no": "WO-20261009-001",
                "lot_div_seq": 1,
            }
        }
    )

    lot_div_no: str = Field(
        ...,
        description="LOT 분할번호(작업지시번호)",
        max_length=50,
    )
    lot_div_seq: int = Field(..., description="LOT 분할순번", ge=1)


class ProdOrderDtlDelResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "rtn_cd": "1",
                "rtn_msg": "삭제 처리되었습니다.",
                "lot_div_no": "WO-20261009-001",
                "lot_div_seq": 1,
            }
        }
    )

    rtn_cd: str = Field(..., description="처리결과코드(1: 성공, 0: 실패)")
    rtn_msg: str = Field(..., description="처리결과메시지")
    lot_div_no: Optional[str] = Field(None, description="LOT 분할번호")
    lot_div_seq: Optional[int] = Field(None, description="LOT 분할순번")
