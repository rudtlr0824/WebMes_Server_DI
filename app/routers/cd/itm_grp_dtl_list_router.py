from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_grp_dtl_list_service import ItmGrpDtlListService
from app.schemas.cd.itm_grp_dtl_list_schema import ItmGrpDtlListResponse

router = APIRouter(
    prefix="/cd/item-group-detail",
    tags=["Code - 품목그룹관리"],
)


@router.get("/{n1st_itm_grp_cd}", response_model=list[ItmGrpDtlListResponse])
def get_item_group_detail_list(
    n1st_itm_grp_cd: str,
    itmGrpClssCd: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmGrpDtlListService.get_item_group_detail_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        n1st_itm_grp_cd=n1st_itm_grp_cd,
        itm_grp_clss_cd=itmGrpClssCd,
    )