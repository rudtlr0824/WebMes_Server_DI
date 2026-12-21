from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.man.jb_mtrl_his_schema import JbMtrlHisResponse
from app.services.man.jb_mtrl_his_service import JbMtrlHisService


router = APIRouter(prefix="/man/jb", tags=["MAN-투입자재"])


@router.get("/mtrl-his", response_model=JbMtrlHisResponse)
def get_mtrl_his(
    ordNo: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return JbMtrlHisService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ord_no=ordNo,
    )