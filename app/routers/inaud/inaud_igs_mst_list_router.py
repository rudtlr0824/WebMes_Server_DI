from datetime import date

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igs_mst_list_schema import (
    InaudIgsMstListResponse,
)
from app.services.inaud.inaud_igs_mst_list_service import (
    InaudIgsMstListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_판매 등록"],
)


@router.get(
    "/igs/mast/list",
    response_model=InaudIgsMstListResponse,
    summary="판매등록 마스터 조회",
    description=(
        "조회기간 및 거래처를 기준으로 판매등록 가능한 수주 마스터 "
        "목록을 조회합니다. 거래처코드가 없으면 전체 거래처를 조회합니다."
    ),
)
def get_inaud_igs_mst_list(
    fm_dt: date = Query(..., alias="fmDt", description="조회 시작일"),
    to_dt: date = Query(..., alias="toDt", description="조회 종료일"),
    co_no: str | None = Query(
        default=None,
        alias="coNo",
        max_length=50,
        description="거래처코드. 미입력 시 전체 거래처 조회",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgsMstListResponse:
    """
    판매등록 마스터 조회
    """

    try:
        return InaudIgsMstListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_no=co_no,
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
                "판매등록 마스터 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
