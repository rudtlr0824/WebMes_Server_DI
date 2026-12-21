from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inuad_mast_ins_schema import (
    InaudMastInsertRequest,
    InaudMastInsertResponse,
)
from app.services.inaud.inuad_mast_ins_service import (
    InaudMastInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_품목 입출고"],
)


@router.post(
    "/mast/insert",
    response_model=InaudMastInsertResponse,
    summary="품목 입출고 마스터 추가",
    description=(
        "품목 입고 또는 품목 출고 마스터를 추가합니다. "
        "ioCd가 I이면 품목입고, O이면 품목출고입니다."
    ),
)
def insert_inaud_mast(
    req: InaudMastInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudMastInsertResponse:
    """
    품목 입출고 마스터 추가

    채널코드와 등록사용자 ID는
    로그인 토큰에서 가져온다.
    """

    try:
        return InaudMastInsertService.insert(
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
                "품목 입출고 마스터 등록 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc