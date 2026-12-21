from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.bom_list_service import BomListService
from app.schemas.cd.bom_list_schema import BomListResponse

router = APIRouter(
    prefix="/cd/bom",
    tags=["Code - BOM 관리"],
)


@router.get("", response_model=list[BomListResponse])
def get_bom_list(
    assy_cd: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return BomListService.get_bom_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        assy_cd=assy_cd,
    )