from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_upd_schema import CltBilUpdReq, CltBilUpdRes
from app.services.sal.clt_bil_upd_service import CltBilUpdService


router = APIRouter(prefix="/sal/clt/bil", tags=["SAL - 수금관리"])


@router.put(
    "/update",
    response_model=CltBilUpdRes,
    summary="Update Collection",
    description="기존 수금번호의 마스터와 디테일을 수정합니다. details는 최종 전체 목록이며 제외한 기존 디테일은 삭제됩니다. cltCd와 cltBilCd는 별도 항목입니다. 신규 필드의 null은 기존값 유지, cltDcRt=0은 할인율 0%, cltBilCd=''는 입금정보 비우기입니다. 할인액은 DB에서 계산하므로 요청에 넣지 않습니다. 수금액+할인액 한도는 DB가 검증합니다.",
)
def update_clt_bil(
    payload: CltBilUpdReq = Body(..., openapi_examples={
        "zero": {"summary": "할인율 0%, 차손처리 N 변경", "value": CltBilUpdReq.model_config["json_schema_extra"]["examples"][0]},
        "discount": {"summary": "할인율 10% 수정", "value": CltBilUpdReq.model_config["json_schema_extra"]["examples"][1]},
        "loss": {"summary": "차손처리 Y 변경", "value": CltBilUpdReq.model_config["json_schema_extra"]["examples"][2]},
        "keep": {"summary": "신규 항목 기존값 유지", "value": CltBilUpdReq.model_config["json_schema_extra"]["examples"][3]},
        "clear": {"summary": "입금정보 비우기 및 할인율 0%", "value": CltBilUpdReq.model_config["json_schema_extra"]["examples"][4]},
    }),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilUpdRes:
    if not current_user.get("chnlCd") or not current_user.get("usrId"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return CltBilUpdService.update_clt_bil(
        db=db, chnl_cd=current_user["chnlCd"], login_usr_id=current_user["usrId"], payload=payload,
    )
