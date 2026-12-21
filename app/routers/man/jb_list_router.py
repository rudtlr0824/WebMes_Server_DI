from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.man.jb_list_schema import JbListResponse
from app.services.man.jb_list_service import JbListService


router = APIRouter(prefix="/man/jb", tags=["MAN-실적등록"])


@router.get("/list", response_model=JbListResponse)
def get_jb_list(
    prodOrdNo: str,
    routCd: str,
    procLotNo: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        prod_ord_no=prodOrdNo,
        rout_cd=routCd,
        proc_lot_no=procLotNo,
    )