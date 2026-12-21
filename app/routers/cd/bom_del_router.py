from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.bom_del_service import BomDeleteService
from app.schemas.cd.bom_del_schema import BomDeleteResponse

router = APIRouter(
    prefix="/cd/bom",
    tags=["Code - BOM 관리"],
)


@router.delete("", response_model=BomDeleteResponse)
def delete_bom(
    assy_cd: str,
    cmpo_cd: str,
    assy_seq: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return BomDeleteService.delete_bom(
        db=db,
        chnl_cd=current_user["chnlCd"],
        assy_cd=assy_cd,
        cmpo_cd=cmpo_cd,
        assy_seq=assy_seq,
    )