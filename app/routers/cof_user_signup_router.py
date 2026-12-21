
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from app.schemas.cof_user_signup_schema import TbCofUserSignupBase, TbCofUserSignupResponse, CofEmailLoginRequest, CofEmailLoginResponse,CofPhoneRequestFindIdRequest,  CofPhoneRequestFindIdResponse,  CofSetNewPasswordRequest, CofSetNewPasswordResponse
from app.services.cof_user_signup_service import create_user_signup, email_login, phone_request_find_id, set_new_password

router = APIRouter(prefix="/TB_COF_USER_SIGNUP", tags=["EmailLogin"])

@router.post(
    "/signup",
    response_model=TbCofUserSignupResponse,
    summary="이메일 회원가입 처리",
    description=(
        "회원가입 기본 요청 데이터 구조 예시:\n\n"
        "- validation_mode: str = 'FULL_SIGNUP'\n"
        "- email: str\n"
        "- password: str\n"
        "- name: str\n"
        "- birth_year: int\n"
        "- birth_date: str  # 'YYYY-MM-DD' 형식\n"
        "- gender: str\n"
        "- phone_number: str\n"
        "- verification_code: Optional[str] = None\n"
        "- terms_agreed: bool = True\n"
        "- privacy_agreed: bool = True\n"
        "- marketing_agreed: bool = False\n"
        "- ip_address: Optional[str] = None\n"
        "- user_agent: Optional[str] = None\n"
        "- device_type: Optional[str] = None\n"
        "- device_id: Optional[str] = None\n"
        "- app_version: Optional[str] = None"
    )
)

def user_signup(item: TbCofUserSignupBase, db: Session = Depends(get_db)):
    """
    ### 🧾 회원가입 API
    - 내부 프로시저: `COF.dbo.PRC_COF_USER_SIGNUP`  
    - 기능: 이메일 + 비밀번호로 신규 사용자 등록  
    - 반환: user_id, session_id, result_code, result_message
    """
    return create_user_signup(db, item)


@router.post("/login", response_model=CofEmailLoginResponse, 
                summary="이메일 로그인", 
                description=(
                    " 내부 프로시저: `COF.dbo.PRC_COF_EMAIL_LOGIN`:\n\n"
                    "- 기능: 이메일 + 비밀번호 기반 사용자 인증 \n"
                    "- 출력: user_id, session_id, result_code, result_message\n"
                )
    )

def email_login_route(
    item: CofEmailLoginRequest, db: Session = Depends(get_db)
):
    """
    ### ☕ 이메일 로그인 API
    - 내부 프로시저: `COF.dbo.PRC_COF_EMAIL_LOGIN`
    - 기능: 이메일 + 비밀번호 기반 사용자 인증
    - 출력: user_id, session_id, result_code, result_message
    """
    result = email_login(db, item)
    if result.result_code not in ("SUCCESS",):
        raise HTTPException(status_code=400, detail=result.model_dump())
    return result

@router.post("/request", response_model=CofPhoneRequestFindIdResponse, summary="아이디 찾기용 휴대폰 인증 요청")
def request_phone_verification(item: CofPhoneRequestFindIdRequest, db: Session = Depends(get_db)):
    """
    ### ☎️ 휴대폰 인증 요청 (아이디 찾기)
    - 내부 저장 프로시저: `dbo.PRC_COF_PHONE_REQUEST_FIND_ID`
    - 입력: phone_number (예: '01012345678')
    - 출력: verification_code, result_code, result_message
    """
    result = phone_request_find_id(db, item)
    if result.result_code != "SUCCESS":
        raise HTTPException(status_code=400, detail=result.model_dump())
    return result

@router.post("/reset", response_model=CofSetNewPasswordResponse, summary="비밀번호 재설정")
def reset_password(item: CofSetNewPasswordRequest, db: Session = Depends(get_db)):
    """
    ### 🔐 비밀번호 재설정 API
    - 내부 프로시저: `dbo.PRC_COF_SET_NEW_PASSWORD`
    - 입력: `reset_token`, `new_password`, `new_password_confirm`
    - 출력: `user_id`, `result_code`, `result_message`
    """
    result = set_new_password(db, item)
    if result.result_code not in ("SUCCESS",):
        raise HTTPException(status_code=400, detail=result.model_dump())
    return result