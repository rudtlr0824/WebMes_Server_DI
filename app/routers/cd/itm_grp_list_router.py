from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_grp_list_service import ItmGrpListService
from app.schemas.cd.itm_grp_list_schema import ItmGrpListResponse

router = APIRouter(
    prefix="/cd/item-group",
    tags=["Code - 품목그룹관리"],
)


@router.get("", response_model=list[ItmGrpListResponse])
def get_item_group_list(
    itmGrpClssCd: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmGrpListService.get_item_group_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_grp_clss_cd=itmGrpClssCd,
    )