from pydantic import BaseModel


class UsrGrpDeleteRequest(BaseModel):
    grpId: str


class UsrGrpDeleteResponse(BaseModel):
    result: int
    message: str