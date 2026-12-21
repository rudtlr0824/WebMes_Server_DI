from pydantic import BaseModel


class SysUsrPgmDeleteRequest(BaseModel):
    usrId: str
    mdlId: str


class SysUsrPgmDeleteResponse(BaseModel):
    result: int
    message: str