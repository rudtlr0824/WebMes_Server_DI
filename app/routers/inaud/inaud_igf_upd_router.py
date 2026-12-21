from decimal import Decimal

from fastapi import (
    APIRouter,
    Body,
    Depends,
    HTTPException,
    Path,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igf_upd_schema import (
    InaudIgfUpdateRequest,
    InaudIgfUpdateResponse,
)
from app.services.inaud.inaud_igf_upd_service import (
    InaudIgfUpdateService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_생산 불출"],
)


@router.put(
    "/igf/{insrl_no}/{insrl_seq}",
    response_model=InaudIgfUpdateResponse,
    summary="생산불출 수정",
    description=(
        "생산불출번호와 순번을 기준으로 생산불출 마스터 및 "
        "상세 내역을 수정합니다."
    ),
)
def update_inaud_igf(
    insrl_no: str = Path(
        ...,
        min_length=1,
        max_length=15,
        description="생산불출번호",
    ),
    insrl_seq: Decimal = Path(
        ...,
        ge=1,
        le=99999,
        multiple_of=1,
        description="생산불출 상세 순번",
    ),
    req: InaudIgfUpdateRequest = Body(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgfUpdateResponse:
    """
    생산불출 수정
    """

    try:
        return InaudIgfUpdateService.update(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            insrl_no=insrl_no,
            insrl_seq=insrl_seq,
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
                "생산불출 수정 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
