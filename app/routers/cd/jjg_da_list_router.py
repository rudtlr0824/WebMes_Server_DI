from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.jjg_da_list_service import JjgDaListService
from app.schemas.cd.jjg_da_list_schema import JjgDaListResponse

router = APIRouter(
    prefix="/cd/jjg",
    tags=["Code - 정전개/역전개"],
)


@router.get("/da", response_model=list[JjgDaListResponse])
def get_jjg_da_list(
    itm_cd: str = Query(...),
    assy_qty: float = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return JjgDaListService.get_jjg_da_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
        assy_qty=assy_qty,
    )