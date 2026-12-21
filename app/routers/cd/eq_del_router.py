from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_del_service import EqDeleteService
from app.schemas.cd.eq_del_schema import EqDeleteResponse

router = APIRouter(
    prefix="/cd/eq",
    tags=["Code - 설비코드관리"],
)


@router.delete("/{prod_eq_no}", response_model=EqDeleteResponse)
def delete_eq(
    prod_eq_no: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqDeleteService.delete_eq(
        db=db,
        chnl_cd=current_user["chnlCd"],
        prod_eq_no=prod_eq_no,
    )