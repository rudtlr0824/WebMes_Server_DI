from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igs_dtl_list_schema import (
    InaudIgsDtlListResponse,
)
from app.services.inaud.inaud_igs_dtl_list_service import (
    InaudIgsDtlListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_판매 등록"],
)


@router.get(
    "/igs/detail/list",
    response_model=InaudIgsDtlListResponse,
    summary="판매등록 품목 조회",
    description="선택한 수주번호와 공정코드를 기준으로 판매등록 대상 품목을 조회합니다.",
)
def get_inaud_igs_dtl_list(
    sl_rlse_no: str = Query(
        ...,
        alias="slRlseNo",
        min_length=1,
        max_length=50,
        description="수주번호",
    ),
    rout_cd: str = Query(
        ...,
        alias="routCd",
        min_length=1,
        max_length=50,
        description="공정코드",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgsDtlListResponse:
    """
    판매등록 품목 조회
    """

    try:
        return InaudIgsDtlListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            sl_rlse_no=sl_rlse_no,
            rout_cd=rout_cd,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "판매등록 품목 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
