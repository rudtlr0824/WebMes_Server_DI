from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.man.jb_upd_schema import (
    JbUpdateRequest,
    JbUpdateResponse,
)

from app.services.man.jb_upd_service import JbUpdateService


router = APIRouter(prefix="/man/jb", tags=["MAN-실적등록"])


@router.put("/update", response_model=JbUpdateResponse)
def update_jb(
    req: JbUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbUpdateService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
        usr_id=current_user["usrId"],
    )