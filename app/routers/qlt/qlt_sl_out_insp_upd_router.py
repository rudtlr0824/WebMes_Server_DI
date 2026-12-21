from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.qlt.qlt_sl_out_insp_upd_schema import (
    QltSlOutInspUpdRequest,
    QltSlOutInspUpdResponse,
)
from app.services.qlt.qlt_sl_out_insp_upd_service import (
    QltSlOutInspUpdService,
)


router = APIRouter(
    prefix="/qlt/sl-out-insp",
    tags=["QLT - 출하검사"],
)


@router.put(
    "",
    response_model=QltSlOutInspUpdResponse,
    summary="출하검사 품질검사 결과 수정",
    description=(
        "출하번호와 순번을 기준으로 검사일자/검사결과/검사수량/비고 등 "
        "출하검사 품질검사 결과를 수정합니다."
    ),
)
def update_qlt_sl_out_insp(
    req: QltSlOutInspUpdRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> QltSlOutInspUpdResponse:
    """
    출하검사 품질검사 결과 수정
    """

    try:
        return QltSlOutInspUpdService.update(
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
                "출하검사 품질검사 결과 수정 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
