from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.rout_del_service import RoutDeleteService
from app.schemas.cd.rout_del_schema import RoutDeleteResponse

router = APIRouter(
    prefix="/cd/rout",
    tags=["Code - 공정코드관리"],
)


@router.delete("/{rout_cd}", response_model=RoutDeleteResponse)
def delete_rout(
    rout_cd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return RoutDeleteService.delete_rout(
        db=db,
        chnl_cd=current_user["chnlCd"],
        rout_cd=rout_cd,
    )