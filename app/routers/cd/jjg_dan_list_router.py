from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.jjg_dan_list_service import JjgDanListService
from app.schemas.cd.jjg_dan_list_schema import JjgDanListResponse

router = APIRouter(
    prefix="/cd/jjg",
    tags=["Code - 정전개/역전개"],
)


@router.get("/dan", response_model=list[JjgDanListResponse])
def get_jjg_dan_list(
    itm_cd: str = Query(...),
    assy_qty: float = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return JjgDanListService.get_jjg_dan_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
        assy_qty=assy_qty,
    )