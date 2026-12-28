from pydantic import BaseModel, Field


# 배포시 사용 
# class LoginRequest(BaseModel):
#     chnlCd: str = Field(..., max_length=50)
#     usrId: str = Field(..., max_length=50)
#     usrPwd: str = Field(..., max_length=200)

# 테스트할때 사용 
class LoginRequest(BaseModel):
    chnlCd: str = Field("C260701-DI")
    usrId: str = Field("DI")
    usrPwd: str = Field(..., min_length=1)


class LoginUser(BaseModel):
    usrId: str
    usrN1stNm: str | None = None


class LoginResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    user: LoginUser | None = None
    accessToken: str | None = None
    refreshToken: str | None = None

class RefreshRequest(BaseModel):
    refreshToken: str

class RefreshResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    accessToken: str | None = None
    refreshToken: str | None = None

class LogoutRequest(BaseModel):
    refreshToken: str

class CommonResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
