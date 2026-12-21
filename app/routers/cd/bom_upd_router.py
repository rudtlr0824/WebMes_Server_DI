from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.bom_upd_service import BomUpdateService
from app.schemas.cd.bom_upd_schema import (
    BomUpdateRequest,
    BomUpdateResponse,
)

router = APIRouter(
    prefix="/cd/bom",
    tags=["Code - BOM 관리"],
)


@router.put("", response_model=BomUpdateResponse)
def update_bom(
    payload: BomUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return BomUpdateService.update_bom(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )