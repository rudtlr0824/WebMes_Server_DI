from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date

class BomUpdateRequest(BaseModel):
    assyCd: str
    cmpoCd: str
    assySeq: int
    newCmpoCd: Optional[str] = Field(
        default=None, max_length=50,
        description="등록된 BOM의 자품번을 변경할 경우 신규 품번을 입력합니다. 입력하지 않으면 기존 자품번을 유지합니다.",
        examples=["PART-002"],
    )

    @field_validator("newCmpoCd")
    @classmethod
    def validate_new_cmpo_cd(cls, value):
        if value is not None and not value.strip():
            raise ValueError("newCmpoCd must not be blank")
        return value

    model_config = {"json_schema_extra": {"example": {
        "assyCd": "ASSY-001", "cmpoCd": "PART-001", "assySeq": 1,
        "newCmpoCd": "PART-002", "routCd": "RT01", "inpQty": 1,
        "torVal": None, "bomDesc": None, "locRmk": None, "eqNo": None,
        "lossRt": None, "mseq": None, "seq": None, "upseq": None,
        "cmpoSeq": None, "useStDt": None, "useEndDt": None,
    }}}

    routCd: Optional[str] = None
    inpQty: Optional[float] = None
    torVal: Optional[float] = None
    bomDesc: Optional[str] = None
    locRmk: Optional[str] = None
    eqNo: Optional[str] = None
    lossRt: Optional[float] = None
    mseq: Optional[int] = None
    seq: Optional[int] = None
    upseq: Optional[int] = None
    cmpoSeq: Optional[int] = None
    useStDt: Optional[date] = None
    useEndDt: Optional[date] = None


class BomUpdateResponse(BaseModel):
    result: int
    message: str
