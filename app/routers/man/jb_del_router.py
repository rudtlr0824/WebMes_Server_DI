from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.man.jb_del_service import JbDeleteService
from app.schemas.man.jb_del_schema import (
    JbDeleteRequest,
    JbDeleteResponse,
)

from app.core.dependencies import get_current_user

router = APIRouter(prefix="/man/jb", tags=["MAN-실적등록"])


@router.delete("", response_model=JbDeleteResponse)
def delete_jb(
    procLotNo: str,
    routItmCd: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbDeleteService.delete_jb(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req={
            "procLotNo": procLotNo,
            "routItmCd": routItmCd,
        },
    )