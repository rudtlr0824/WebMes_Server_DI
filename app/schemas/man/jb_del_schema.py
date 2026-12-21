from pydantic import BaseModel


class JbDeleteRequest(BaseModel):
    procLotNo: str
    routItmCd: str


class JbDeleteResponse(BaseModel):
    rtnCd: str
    rtnMsg: str