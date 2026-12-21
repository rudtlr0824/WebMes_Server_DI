# app/schemas/pur/pur_cal_clz_close_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import AliasChoices, BaseModel, Field


class PurCalClzCloseItem(BaseModel):
    insrl_no: str = Field(
        ...,
        max_length=15,
        validation_alias=AliasChoices("insrl_no", "insrlNo"),
        description="입고검수번호",
    )
    insrl_seq: int = Field(
        ...,
        validation_alias=AliasChoices("insrl_seq", "insrlSeq"),
        description="입고검수순번",
    )


class PurCalClzCloseReq(BaseModel):
    fm_dt: Optional[str] = Field(
        None,
        pattern=r"^\d{6}$",
        validation_alias=AliasChoices("fm_dt", "fmDt"),
        description="정산년월(YYYYMM, 마감 취소 시 생략 가능)",
    )
    clz_flg: str = Field(
        ...,
        pattern=r"^[YN]$",
        validation_alias=AliasChoices("clz_flg", "clzFlg"),
        description="마감여부",
    )
    items: list[PurCalClzCloseItem] = Field(
        ...,
        min_length=1,
        validation_alias=AliasChoices("items"),
        description="마감할 입고검수 상세 목록",
    )


class PurCalClzCloseRes(BaseModel):
    rtn_cd: str
    rtn_msg: str
