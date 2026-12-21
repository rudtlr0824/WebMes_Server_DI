from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_rep_list_service import ItmRepListService
from app.schemas.cd.itm_rep_list_schema import ItmRepListResponse

router = APIRouter(
    prefix="/cd/item-rep",
    tags=["Code - 품목군관리"],
)


@router.get("", response_model=list[ItmRepListResponse])
def get_item_rep_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRepListService.get_item_rep_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )