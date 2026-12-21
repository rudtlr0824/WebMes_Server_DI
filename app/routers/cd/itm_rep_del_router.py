from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_rep_del_service import ItmRepDeleteService
from app.schemas.cd.itm_rep_del_schema import (
    ItmRepDeleteRequest,
    ItmRepDeleteResponse,
)

router = APIRouter(
    prefix="/cd/item-rep",
    tags=["Code - 품목군관리"],
)


@router.delete("/{car_tp_cd}", response_model=ItmRepDeleteResponse)
def delete_item_rep(
    car_tp_cd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRepDeleteService.delete_item_rep(
        db=db,
        chnl_cd=current_user["chnlCd"],
        car_tp_cd=car_tp_cd,
    )