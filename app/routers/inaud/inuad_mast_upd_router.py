from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inuad_mast_upd_schema import (
    InaudMastUpdateRequest,
    InaudMastUpdateResponse,
)
from app.services.inaud.inuad_mast_upd_service import (
    InaudMastUpdateService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_품목 입출고"],
)


@router.put(
    "/mast/update",
    response_model=InaudMastUpdateResponse,
    summary="품목입출고 마스터 수정",
    description=(
        "수불번호를 기준으로 품목입출고 마스터를 수정합니다. "
        "채널코드와 수정사용자 ID는 로그인 정보에서 가져옵니다."
    ),
)
def update_inaud_mast(
    req: InaudMastUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudMastUpdateResponse:
    """
    품목입출고 마스터 수정

    로그인 정보:
        current_user["chnlCd"]
        current_user["usrId"]
    """

    try:
        return InaudMastUpdateService.update(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            req=req,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드 또는 사용자 ID를 "
                "확인할 수 없습니다. 다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "품목입출고 마스터 수정 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc