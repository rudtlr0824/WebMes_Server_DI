from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_list_service import ItmListService
from app.schemas.cd.itm_list_schema import ItmListResponse

router = APIRouter(
    prefix="/cd/item",
    tags=["Code - 품목마스터관리"],
)


@router.get("", response_model=list[ItmListResponse])
def get_item_list(
    itmGrpClssCd: str | None = Query(None, description="품목분류코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmListService.get_item_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_grp_clss_cd=itmGrpClssCd,
    )