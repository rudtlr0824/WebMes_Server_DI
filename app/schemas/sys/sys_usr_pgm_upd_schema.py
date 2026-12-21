from pydantic import BaseModel


class SysUsrPgmUpdateRequest(BaseModel):
    usrId: str
    mdlId: str
    visFlg: str   # 'Y' or 'N'
    updFlg: str   # 'Y' or 'N'


class SysUsrPgmUpdateResponse(BaseModel):
    result: int
    message: str