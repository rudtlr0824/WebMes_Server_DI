# 수금정보 삭제 API 구현 결과

작업일: 2026-10-19

## 파일 및 API

- 신규 Schema: `app/schemas/sal/clt_bil_del_schema.py`
- 신규 Service: `app/services/sal/clt_bil_del_service.py`
- 신규 Router: `app/routers/sal/clt_bil_del_router.py`
- 신규 테스트: `tests/test_clt_bil_del_api.py`
- 신규 보고서: `docs/clt_bil_del_api_report.md`
- 기존 파일 수정: `app/main.py` — Router import 및 include_router 등록

`DELETE /sal/clt/bil/delete`를 메인 앱과 OpenAPI에 등록했다. Swagger Tag는 `SAL - 수금관리`, Summary는 `Delete Collection`이다. Request/Response Example 및 모든 필드의 한글 설명을 제공한다. 기존 수금수정 및 판매관리 수주삭제 구현을 확인하고 같은 Schema → Service → Router, Session 및 raw cursor 바인딩·트랜잭션 패턴을 적용했다.

## 요청과 인증

JSON Body는 다음 두 필드만 허용한다.

| 필드 | 타입/제약 | DB 파라미터 |
|---|---|---|
| areaCd | 필수 str, 1~20자, trim 후 공백 불가 | @AREA_CD |
| cltBilNo | 필수 str, 1~20자, trim 후 공백 불가 | @CLT_BIL_NO |

```json
{"areaCd": "100", "cltBilNo": "AP261019-0001"}
```

`get_current_user`로 인증하고 `current_user["chnlCd"]`를 @CHNL_CD, `current_user["usrId"]`를 @USR_ID에 전달한다. 둘 중 누락 시 401이다. Body에 chnlCd, usrId, cltAmt, details 등 추가 필드를 넣으면 422로 거부한다. Query로 채널·사용자를 보내도 로그인 신원을 대체하지 않으며 OpenAPI에 Query를 노출하지 않는다. 입력 누락·공백·길이 오류는 422이며 DB를 실행하지 않는다.

## 호출 및 응답

SQLAlchemy Session이 소유한 연결에서 기존 수금 수정/판매 삭제 Service처럼 raw cursor로 아래 한 프로시저만 실행한다. `?` 플레이스홀더에 `(chnl_cd, payload.areaCd, payload.cltBilNo, login_usr_id)`를 바인딩한다. SQL 문자열에 입력값을 보간하지 않는다.

```sql
EXEC dbo.SP_SAL_CLT_BIL_DELETE
     @CHNL_CD = ?, @AREA_CD = ?, @CLT_BIL_NO = ?, @USR_ID = ?;
```

| DB 결과 | 응답 필드 | Python 타입 |
|---|---|---|
| RTN_CD | rtnCd | str |
| CHNL_CD | chnlCd | str |
| AREA_CD | areaCd | str |
| CLT_BIL_NO | cltBilNo | str |
| CLT_CO_CD | cltCoCd | str |
| CLT_AMT | cltAmt | Decimal |
| MST_DEL_CNT | mstDelCnt | int |
| DTL_DEL_CNT | dtlDelCnt | int |
| DEL_USR_ID | delUsrId | str |

별도 응답 래퍼 없이 9개 필드를 반환하며 성공 HTTP 상태는 기존 저장 API와 같은 200이다. 금액·건수는 DB 값을 그대로 전달한다. Decimal은 기존 Pydantic 정책에 따라 정밀도를 유지한 JSON 문자열이며 float 변환·반올림하지 않는다. 디테일 0건 결과도 그대로 반환한다.

## 삭제·채번·트랜잭션

마스터와 연결 디테일 전체의 물리 삭제, 거래처 잠금 및 삭제 후 집계 제외는 기존 DB 프로시저에 위임한다. Service는 테이블 직접 DELETE, 별도 이력 저장, 자동채번 호출·초기화·번호 재사용 로직을 수행하지 않는다. 기존 수금조회·등록·수정 파일과 프로시저·테이블은 변경하지 않았다.

Session은 기존 autocommit=False 설정을 유지한다. 결과셋 앞의 row count 메시지를 건너뛰고 성공 응답을 검증한 뒤 남은 메시지를 소비하여 지연 오류를 확인한다. cursor를 닫고 db.commit()을 호출한다. 실행·결과 검증·커밋 실패 시 db.rollback() 후 원래 예외를 공통 handler로 전달하며 자동 재시도하지 않는다. 별도의 BEGIN TRAN은 추가하지 않았다.

RTN_CD가 OK가 아니거나 결과가 없거나 필수 응답이 잘못된 경우 성공으로 반환하지 않는다. SQL THROW 업무 오류는 기존 공통 정책에 따라 400(기존 중복코드 오류는 409), 시스템 오류는 민감정보를 숨긴 500으로 처리한다. 프로시저 내부 트랜잭션과 실제 Session 커밋의 상호작용은 실DB 검증이 필요하다. 프로시저가 외부 트랜잭션까지 확정하면 Python rollback으로 이미 확정된 변경을 취소할 수 없다.

## 자동 검증

전체 테스트 **91개 통과**: 신규 10개 + 기존 81개.

- 9개 반환 필드 및 최대 Decimal 정밀도, 마스터/다건 디테일 삭제 건수 전달
- 로그인 신원과 대상 영업지역·수금번호 바인딩, 단일 프로시저 호출 및 직접 DML/채번 호출 부재
- 필수값·공백·길이·Body 누락 검증, 금액·디테일·신원 위조 필드 거부
- 인증 필요 및 로그인 신원 누락 차단
- 없는 번호·잘못된 지역·잠금 실패 Mock 업무 오류 전달, 재시도 부재
- 시스템·지연 SQL·커밋 오류 시 롤백 호출, 결과 누락/실패/잘못된 결과를 성공으로 반환하지 않음
- row count 메시지, 디테일 0건, cursor 종료
- OpenAPI Body·인증·태그·Summary·필드 및 기존 5개 수금 API 유지

기존 수금등록·수정·조회와 판매/인증/공지 파일 테스트도 통과했다. 테스트는 가상환경에 없는 httpx를 기존 로컬 Anaconda 설치에서 프로세스 한정으로 참조했다.

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

## 실DB 검증 및 미검증 사항

기존 DB 설정으로 timeout=5 연결 후 sys.parameters에서 SP_SAL_CLT_BIL_DELETE 파라미터 이름·타입·길이를 확인하려 했으나 연결 단계에서 SQLSTATE 08001이 발생했다. 실제 파라미터와 요청서의 차이를 확인할 수 없어 요청서의 4개 입력·9개 출력 계약으로 구현했다.

**실제 삭제 프로시저는 실행하지 않았다.** 공용/운영 KSTD 데이터를 삭제하거나 변경하지 않았다. 따라서 마스터 1건·디테일 전체 실제 삭제, 다른 번호/지역/채널 데이터 보존, 부분 삭제 없는 전체 롤백, 잠금 동작, 채번 마지막 번호 보존 및 재사용 방지, 삭제 후 수금 목록 제외와 수주 기수금액 감소·미수잔액 증가, SQL/API 실데이터 비교는 미검증이다. Mock은 바인딩·반환값·트랜잭션 메서드 호출을 검증하며 DB 삭제 결과를 증명하지 않는다. 안전한 테스트 전용 DB 또는 승인된 롤백 검증에서 확인해야 한다. 기존 API 실DB 동작 역시 미검증이다.
