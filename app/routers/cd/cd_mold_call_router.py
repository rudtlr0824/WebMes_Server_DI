from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_mold_call_schema import CdMoldCallResponse
from app.services.cd.cd_mold_call_service import CdMoldCallService

router = APIRouter(
    prefix="/cd/mold-call",
    tags=["Code - 콤보조회"]
)


@router.get(
    "",
    response_model=CdMoldCallResponse,
    summary="Get Mold Combo List"
)
def get_cd_mold_call(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    chnl_cd = current_user["chnlCd"] if isinstance(current_user, dict) else current_user.chnlCd

    return CdMoldCallService.get_cd_mold_call(
        db=db,
        chnl_cd=chnl_cd,
    )