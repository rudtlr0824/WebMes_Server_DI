from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_tmp_ins_schema import (
    InaudTmpInsertRequest,
    InaudTmpInsertResponse,
)
from app.services.inaud.inaud_tmp_ins_service import (
    InaudTmpInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 가입고"],
)


@router.post(
    "/tmp",
    response_model=InaudTmpInsertResponse,
    summary="발주 가입고 등록",
    description=(
        "선택한 발주 품목에 대해 가입고번호를 생성하고 LOT 관련 정보를 "
        "처리한 후 가입고 내역을 등록합니다."
    ),
)
def insert_inaud_tmp(
    req: InaudTmpInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudTmpInsertResponse:
    """
    발주 가입고 등록
    """

    try:
        return InaudTmpInsertService.insert(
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
                "발주 가입고 등록 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
