from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_etc_insp_upd_schema import (
    QltEtcInspUpdRequest,
    QltEtcInspUpdResponse,
)
from app.services.qlt.qlt_etc_insp_upd_service import (
    QltEtcInspUpdService,
)


router = APIRouter(
    prefix="/qlt/etc-insp",
    tags=["QLT - 기타작업검사"],
)


@router.put(
    "",
    response_model=QltEtcInspUpdResponse,
    summary="기타작업검사 품질검사 결과 수정",
    description=(
        "LOT 분할번호와 순번을 기준으로 검사일자/판정/양품·불량수량 등 "
        "기타작업검사 품질검사 결과를 수정합니다."
    ),
)
def update_qlt_etc_insp(
    req: QltEtcInspUpdRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltEtcInspUpdResponse:
    """
    기타작업검사 품질검사 결과 수정
    """

    try:
        return QltEtcInspUpdService.update(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            req=req,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드 또는 사용자 ID를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "기타작업검사 품질검사 결과 수정 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
