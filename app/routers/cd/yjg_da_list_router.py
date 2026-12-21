from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.yjg_da_list_service import YjgDaListService
from app.schemas.cd.yjg_da_list_schema import YjgDaListResponse

router = APIRouter(
    prefix="/cd/yjg",
    tags=["Code - 정전개/역전개"],
)


@router.get("/da", response_model=list[YjgDaListResponse])
def get_yjg_da_list(
    itm_cd: str = Query(...),
    assy_qty: float = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return YjgDaListService.get_yjg_da_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
        assy_qty=assy_qty,
    )