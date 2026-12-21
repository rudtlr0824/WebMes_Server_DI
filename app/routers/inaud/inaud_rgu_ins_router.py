from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_rgu_ins_schema import (
    InaudRguInsertRequest,
    InaudRguInsertResponse,
)
from app.services.inaud.inaud_rgu_ins_service import (
    InaudRguInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 정입고"],
)


@router.post(
    "/rgu",
    response_model=InaudRguInsertResponse,
    summary="발주 정입고 등록",
    description=(
        "검사 완료된 가입고 대상을 기준으로 발주 정입고 "
        "마스터 및 상세 내역을 등록합니다."
    ),
)
def insert_inaud_rgu(
    req: InaudRguInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudRguInsertResponse:
    """
    발주 정입고 등록
    """

    try:
        return InaudRguInsertService.insert(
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
                "발주 정입고 등록 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
