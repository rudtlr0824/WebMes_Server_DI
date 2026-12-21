from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_usr_pgm_service import SysUsrPgmService
from app.schemas.sys.sys_usr_pgm_schema import SysUsrPgmResponse

router = APIRouter(
    prefix="/sys/user-program",
    tags=["SYS - 사용자 메뉴관리"],
)


# 변경 전:
# GET /sys/user-program/{usr_id}
#
# 변경 후:
# GET /sys/user-program?grpId=그룹ID&usrId=사용자ID
#
# 사용 예시:
# 1) 그룹 권한 조회: /sys/user-program?grpId=61262
# 2) 사용자 권한 조회: /sys/user-program?grpId=61262&usrId=TEST0611
# 3) 사용자만 조회: /sys/user-program?usrId=TEST0611
@router.get("", response_model=list[SysUsrPgmResponse])
def get_user_program_list(
    # 그룹 선택 시 들어오는 값
    grpId: str | None = Query(None, description="그룹 ID"),

    # 사용자 선택 시 들어오는 값
    usrId: str | None = Query(None, description="사용자 ID"),

    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysUsrPgmService.get_user_program_list(
        db=db,
        chnl_cd=current_user["chnlCd"],

        # 기존에는 로그인 사용자의 grpId를 강제로 넣었지만,
        # 이제는 화면에서 선택한 그룹 ID를 넘긴다.
        grp_id=grpId,

        # 기존에는 path의 usr_id만 받았지만,
        # 이제는 Swagger query parameter usrId로 받는다.
        usr_id=usrId,
    )