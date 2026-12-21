from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.rout_list_service import RoutListService
from app.schemas.cd.rout_list_schema import RoutListResponse

router = APIRouter(
    prefix="/cd/rout",
    tags=["Code - 공정코드관리"],
)


@router.get("", response_model=list[RoutListResponse])
def get_rout_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return RoutListService.get_rout_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )