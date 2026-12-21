from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_grp_del_service import UsrGrpDeleteService
from app.schemas.sys.usr_grp_del_schema import (
    UsrGrpDeleteRequest,
    UsrGrpDeleteResponse,
)

router = APIRouter(
    prefix="/sys/group",
    tags=["SYS - 사용자관리"],
)


@router.delete("", response_model=UsrGrpDeleteResponse)
def delete_group(
    payload: UsrGrpDeleteRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return UsrGrpDeleteService.delete_group(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )