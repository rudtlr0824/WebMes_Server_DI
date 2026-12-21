from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.man.jb_ins_service import JbInsertService
from app.schemas.man.jb_ins_schema import (
    JbInsertRequest,
    JbInsertResponse,
)

from app.core.dependencies import get_current_user

router = APIRouter(prefix="/man/jb", tags=["MAN-실적등록"])


@router.post("/insert", response_model=JbInsertResponse)
def insert_jb(
    req: JbInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbInsertService.insert_jb(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
        usr_id=current_user["usrId"],
    )