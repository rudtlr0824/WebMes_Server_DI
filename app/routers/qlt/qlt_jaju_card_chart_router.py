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

from app.schemas.qlt.qlt_jaju_card_chart_schema import (
    QltJajuCardChartResponse,
)
from app.services.qlt.qlt_jaju_card_chart_service import (
    QltJajuCardChartService,
)


router = APIRouter(
    prefix="/qlt/jaju-card-chart",
    tags=["QLT - 자주검사현황"],
)


@router.get(
    "",
    response_model=QltJajuCardChartResponse,
    summary="자주검사현황 카드/도넛 차트 조회",
    description="조회기간 기준으로 자주검사 전체/완료/진행중/미검사/불합격/합격 건수와 완료율을 조회합니다.",
)
def get_qlt_jaju_card_chart(
    fm_dt: date = Query(
        ...,
        alias="fmDt",
        description="조회 시작일 (YYYY-MM-DD)",
    ),
    to_dt: date = Query(
        ...,
        alias="toDt",
        description="조회 종료일 (YYYY-MM-DD)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltJajuCardChartResponse:
    """
    자주검사현황 카드/도넛 차트 조회
    """

    try:
        return QltJajuCardChartService.get_chart(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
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
                "자주검사현황 차트 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
