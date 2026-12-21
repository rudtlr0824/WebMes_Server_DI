from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_bck_trck_schema import (
    InaudLotBckTrckResponse,
)
from app.services.inaud.inaud_lot_bck_trck_service import (
    InaudLotBckTrckService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 역추적"],
)


@router.get(
    "/lot/back-track",
    response_model=InaudLotBckTrckResponse,
    summary="LOT 역추적 품목 조회",
    description=(
        "LOT 역추적 메뉴의 마스터 화면에서 LOT 재고 이력이 존재하는 품목 "
        "목록을 조회합니다. 같은 품목에 여러 LOT가 존재해도 품목코드, "
        "품명, 규격 기준으로 중복 없이 반환합니다."
    ),
)
def get_inaud_lot_bck_trck(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotBckTrckResponse:
    """
    LOT 역추적 품목 조회
    """

    try:
        return InaudLotBckTrckService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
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
                "LOT 역추적 품목 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
