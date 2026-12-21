from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_ins_schema import CltBilInsReq, CltBilInsRes
from app.services.sal.clt_bil_ins_service import CltBilInsService


router = APIRouter(prefix="/sal/clt/bil", tags=["SAL - 수금관리"])


@router.post(
    "/insert",
    response_model=CltBilInsRes,
    summary="Insert Collection",
    description="동일 거래처의 여러 수주에 대해 실제 수금액을 등록합니다. cltCd는 수금방법, cltBilCd는 별도의 입금정보입니다. 할인율은 이번 실제 수금액에 적용하며 할인액과 합계는 DB에서 계산하므로 요청에 넣지 않습니다. lossFlg는 Y/N 저장만 수행합니다.",
)
def insert_clt_bil(
    payload: CltBilInsReq = Body(..., openapi_examples={
        "zero": {"summary": "할인율 0% 다건 등록", "value": CltBilInsReq.model_config["json_schema_extra"]["examples"][0]},
        "discount": {"summary": "할인율 10% 다건 등록", "value": CltBilInsReq.model_config["json_schema_extra"]["examples"][1]},
        "loss": {"summary": "할인율 10%, 차손처리 Y", "value": CltBilInsReq.model_config["json_schema_extra"]["examples"][2]},
    }),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilInsRes:
    if not current_user.get("chnlCd") or not current_user.get("usrId"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return CltBilInsService.insert_clt_bil(
        db=db, chnl_cd=current_user["chnlCd"], login_usr_id=current_user["usrId"], payload=payload,
    )
