from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.man.jb_rout_list_service import JbRoutListService
from app.schemas.man.jb_rout_list_schema import JbRoutListResponse

from app.core.dependencies import get_current_user

router = APIRouter(prefix="/man/jb/rout", tags=["MAN-실적등록"])


@router.get("/list", response_model=JbRoutListResponse)
def get_jb_rout_list(
    prodOrdNo: str,   
    procLotNo: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbRoutListService.get_jb_rout_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        prod_ord_no=prodOrdNo, 
        proc_lot_no=procLotNo,
    )