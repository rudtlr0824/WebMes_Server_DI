from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.man.inaud_save_schema import (
    InaudSaveRequest,
    InaudSaveResponse,
)

from app.services.man.inaud_save_service import InaudSaveService


router = APIRouter(prefix="/man/inaud", tags=["MAN-투입자재"])


@router.post("/save", response_model=InaudSaveResponse)
def save_inaud(
    req: InaudSaveRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return InaudSaveService.save(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
        usr_id=current_user["usrId"],
    )