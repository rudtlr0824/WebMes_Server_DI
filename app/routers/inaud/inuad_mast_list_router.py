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

from app.schemas.inaud.inuad_mast_list_schema import (
    InaudMastListResponse,
)
from app.services.inaud.inuad_mast_list_service import (
    InaudMastListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_품목 입출고"],
)


@router.get(
    "/mast/list",
    response_model=InaudMastListResponse,
    summary="품목 입출고 마스터 목록 조회",
    description=(
        "로그인 사용자의 채널코드를 기준으로 "
        "품목입고 또는 품목출고 마스터 목록을 조회합니다. "
        "ioCd가 I이면 품목입고, O이면 품목출고입니다."
    ),
)
def get_inaud_mast_list(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="조회 시작일",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="조회 종료일",
    ),
    io_cd: str = Query(
        ...,
        alias="ioCd",
        min_length=1,
        max_length=1,
        pattern="^[IOio]$",
        description="입출고 구분코드: I=품목입고, O=품목출고",
    ),
    co_cd: str | None = Query(
        default=None,
        alias="coCd",
        description="거래처코드. 미입력 시 전체 거래처 조회",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudMastListResponse:
    """
    품목 입출고 마스터 목록 조회

    CHNL_CD는 입력받지 않고 로그인 정보에서 가져온다.

    ioCd:
        I = 품목입고
        O = 품목출고
    """

    try:
        return InaudMastListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            io_cd=io_cd,
            co_cd=co_cd,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "품목 입출고 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc