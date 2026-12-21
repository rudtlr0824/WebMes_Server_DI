from pydantic import BaseModel


class SysUsrPgmInsertRequest(BaseModel):
    usrId: str
    mdlId: str
    visFlg: str   # 'Y' or 'N'
    updFlg: str   # 'Y' or 'N'


class SysUsrPgmInsertResponse(BaseModel):
    result: int
    message: str