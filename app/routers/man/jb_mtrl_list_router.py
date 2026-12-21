from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.man.jb_mtrl_list_schema import (
    JbMtrlListResponse,
)

from app.services.man.jb_mtrl_list_service import JbMtrlListService


router = APIRouter(prefix="/man/jb", tags=["MAN-투입자재"])


@router.get("/mtrl-list", response_model=JbMtrlListResponse)
def get_mtrl_list(
    lotDivNo: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbMtrlListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        lot_div_no=lotDivNo,
    )