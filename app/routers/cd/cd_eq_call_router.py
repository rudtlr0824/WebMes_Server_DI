from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_eq_call_schema import CdEqCallResponse
from app.services.cd.cd_eq_call_service import CdEqCallService

router = APIRouter(
    prefix="/cd/eq-call",
    tags=["Code - 콤보조회"]
)


@router.get(
    "",
    response_model=CdEqCallResponse,
    summary="Get Equipment Combo List"
)
def get_cd_eq_call(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return CdEqCallService.get_cd_eq_call(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )