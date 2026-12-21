USE [KSTD];

SET NOCOUNT ON;
SET XACT_ABORT ON;

/*
    C250915-SY 프레스 가공업체 품목 라우팅 테스트데이터

    생성 범위
    - 신규 공정 마스터: 4건
    - 대상 품목: PRD-PRS-001 ~ PRD-PRS-020
    - 품목별 라우팅: 100건

    공정코드 선정 근거
    - C250915-SY에서 공정 마스터와 기존 품목 라우팅 모두에 사용되지 않은 코드이다.
    - 기존 정상 채널이 사용하는 3자리 숫자형 공정코드 패턴을 따른다.
    - 110: 절단, 200: 프레스, 710: 검사, 720: 포장
    - 기존 650(가공), 500(용접)은 변경 없이 재사용한다.

    LOC_CD 처리
    - C250915-SY에는 연결 가능한 LOCATION 마스터 데이터가 없다.
    - TB_PROD_ROUT.LOC_CD와 SP_CD_ROUT_INSERT의 @LOC_CD는 NULL을 허용한다.
    - 존재하지 않는 LOCATION을 임의 연결하지 않고 신규 4공정 모두 NULL로 등록한다.

    안전장치
    - 기본값 @APPLY = 0: 전체 등록 및 검증 후 ROLLBACK
    - 실제 반영 시에만 @APPLY = 1로 변경
    - 기존 공정/품목/프로시저/트리거는 수정하거나 삭제하지 않는다.
    - 영구 테이블에 직접 INSERT하지 않고 기존 등록 프로시저만 사용한다.
*/

DECLARE @APPLY BIT = 0;
DECLARE @CHNL_CD VARCHAR(25) = 'C250915-SY';
DECLARE @LOGIN_USR_ID VARCHAR(20) = 'SY';
DECLARE @PROD_CLSS_CD VARCHAR(25) = '100';
DECLARE @BASE_ROUT_SEQ INT;

IF DB_NAME() <> 'KSTD'
    THROW 52000, 'KSTD 데이터베이스에서만 실행할 수 있습니다.', 1;

IF @CHNL_CD <> 'C250915-SY'
    THROW 52001, 'CHNL_CD는 C250915-SY로 고정해야 합니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_USR
     WHERE CHNL_CD = @CHNL_CD
       AND USR_ID = @LOGIN_USR_ID
       AND ISNULL(DELT_FLG, 'N') <> 'Y'
)
    THROW 52002, '등록 사용자 SY를 확인할 수 없습니다.', 1;

CREATE TABLE #ItemPlan
(
      ITM_CD VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL PRIMARY KEY
    , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , ROUT_TYPE CHAR(1) COLLATE DATABASE_DEFAULT NOT NULL
    , EXPECTED_ROUT_CNT INT NOT NULL
);

INSERT INTO #ItemPlan (ITM_CD, ITM_NM, ROUT_TYPE, EXPECTED_ROUT_CNT)
VALUES
 ('PRD-PRS-001', N'프론트 브라켓 LH',       'A', 4)
,('PRD-PRS-002', N'프론트 브라켓 RH',       'A', 4)
,('PRD-PRS-003', N'리어 마운팅 브라켓',     'B', 5)
,('PRD-PRS-004', N'사이드 고정 브라켓',     'A', 4)
,('PRD-PRS-005', N'서포트 브라켓',          'B', 5)
,('PRD-PRS-006', N'베이스 플레이트 소형',   'A', 4)
,('PRD-PRS-007', N'마운팅 플레이트',        'B', 5)
,('PRD-PRS-008', N'보강 플레이트',          'B', 5)
,('PRD-PRS-009', N'가이드 플레이트',        'A', 4)
,('PRD-PRS-010', N'모터 베이스 플레이트',   'C', 6)
,('PRD-PRS-011', N'어퍼 커버',               'B', 5)
,('PRD-PRS-012', N'로어 커버',               'B', 5)
,('PRD-PRS-013', N'사이드 커버 LH',          'B', 5)
,('PRD-PRS-014', N'프론트 아우터 패널',      'C', 6)
,('PRD-PRS-015', N'이너 보강 패널',          'C', 6)
,('PRD-PRS-016', N'리테이너 클립',           'A', 4)
,('PRD-PRS-017', N'서포트 프레임',           'C', 6)
,('PRD-PRS-018', N'하우징 커버',             'B', 5)
,('PRD-PRS-019', N'리인포스먼트 프레임',     'C', 6)
,('PRD-PRS-020', N'배터리 트레이 패널',      'C', 6);

IF (SELECT COUNT(*) FROM #ItemPlan) <> 20
    THROW 52003, '대상 품목 계획 건수는 20건이어야 합니다.', 1;

IF (SELECT SUM(EXPECTED_ROUT_CNT) FROM #ItemPlan) <> 100
    THROW 52004, '품목 라우팅 계획 건수는 100건이어야 합니다.', 1;

IF (SELECT COUNT(*) FROM #ItemPlan WHERE ROUT_TYPE = 'A') <> 6
    THROW 52005, '단순형 품목은 6건이어야 합니다.', 1;

IF (SELECT COUNT(*) FROM #ItemPlan WHERE ROUT_TYPE = 'B') <> 8
    THROW 52006, '일반 가공형 품목은 8건이어야 합니다.', 1;

IF (SELECT COUNT(*) FROM #ItemPlan WHERE ROUT_TYPE = 'C') <> 6
    THROW 52007, '복합 가공형 품목은 6건이어야 합니다.', 1;

IF
(
    SELECT COUNT(*)
      FROM dbo.TB_CD_ITM I
      JOIN #ItemPlan P
        ON P.ITM_CD = I.ITM_CD
     WHERE I.CHNL_CD = @CHNL_CD
) <> 20
    THROW 52008, 'PRD-PRS-001 ~ PRD-PRS-020 품목 20건을 확인할 수 없습니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM #ItemPlan P
      LEFT JOIN dbo.TB_CD_ITM I
        ON I.CHNL_CD = @CHNL_CD
       AND I.ITM_CD = P.ITM_CD
     WHERE I.ITM_CD IS NULL
)
    THROW 52009, '등록되지 않은 대상 품목이 있습니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN #ItemPlan P
        ON P.ITM_CD = M.ITM_CD
     WHERE M.CHNL_CD = @CHNL_CD
)
    THROW 52010, '대상 품목에 기존 라우팅이 존재합니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_LOT_DIV L
      JOIN #ItemPlan P
        ON P.ITM_CD = L.ITM_CD
     WHERE L.CHNL_CD = @CHNL_CD
)
    THROW 52011, '대상 품목에 기존 작업지시가 존재합니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT
     WHERE CHNL_CD = @CHNL_CD
       AND ROUT_CD = '650'
       AND ISNULL(DELT_FLG, 'N') = 'N'
)
    THROW 52012, '기존 가공 공정 650이 없거나 비활성 상태입니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT
     WHERE CHNL_CD = @CHNL_CD
       AND ROUT_CD = '500'
       AND ISNULL(DELT_FLG, 'N') = 'N'
)
    THROW 52013, '기존 용접 공정 500이 없거나 비활성 상태입니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_CLSS_CD
     WHERE CHNL_CD = @CHNL_CD
       AND CLSS_TP_CD = 'L-005'
       AND CLSS_CD = @PROD_CLSS_CD
       AND USE_ST_DT <= GETDATE()
       AND USE_END_DT >= GETDATE()
       AND DELT_FLG = 'N'
)
    THROW 52014, '생산구분 100(사내자작)을 확인할 수 없습니다.', 1;

SELECT @BASE_ROUT_SEQ = ISNULL(MAX(CONVERT(INT, ROUT_ORD_SEQ)), 0)
  FROM dbo.TB_PROD_ROUT
 WHERE CHNL_CD = @CHNL_CD;

CREATE TABLE #NewRoute
(
      ROUT_ORDER INT NOT NULL PRIMARY KEY
    , ROUT_CD VARCHAR(10) COLLATE DATABASE_DEFAULT NOT NULL UNIQUE
    , ROUT_NM VARCHAR(100) COLLATE DATABASE_DEFAULT NOT NULL
    , ROUT_ORD_SEQ INT NOT NULL UNIQUE
    , LOC_CD VARCHAR(50) COLLATE DATABASE_DEFAULT NULL
    , ROUT_RMK VARCHAR(200) COLLATE DATABASE_DEFAULT NOT NULL
);

INSERT INTO #NewRoute
(
    ROUT_ORDER, ROUT_CD, ROUT_NM, ROUT_ORD_SEQ, LOC_CD, ROUT_RMK
)
VALUES
 (1, '110', N'절단',   @BASE_ROUT_SEQ + 1, NULL, N'프레스 테스트데이터 신규 공정')
,(2, '200', N'프레스', @BASE_ROUT_SEQ + 2, NULL, N'프레스 테스트데이터 신규 공정')
,(3, '710', N'검사',   @BASE_ROUT_SEQ + 3, NULL, N'프레스 테스트데이터 신규 공정')
,(4, '720', N'포장',   @BASE_ROUT_SEQ + 4, NULL, N'프레스 테스트데이터 신규 공정');

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT R
      JOIN #NewRoute N
        ON N.ROUT_CD = R.ROUT_CD
     WHERE R.CHNL_CD = @CHNL_CD
)
    THROW 52015, '신규 공정코드가 TB_PROD_ROUT에 이미 존재합니다.', 1;

/*
    기존 매핑이 신규 코드에 사후 연결되는 문제도 차단한다.
    공정 마스터에는 없지만 기존 품목 매핑에서 사용 중인 코드도 재사용하지 않는다.
*/
IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN #NewRoute N
        ON N.ROUT_CD = M.ROUT_CD
     WHERE M.CHNL_CD = @CHNL_CD
)
    THROW 52016, '신규 공정코드가 기존 품목 라우팅에서 이미 사용 중입니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT R
      JOIN #NewRoute N
        ON N.ROUT_ORD_SEQ = R.ROUT_ORD_SEQ
     WHERE R.CHNL_CD = @CHNL_CD
)
    THROW 52017, '신규 공정순번이 기존 공정순번과 중복됩니다.', 1;

CREATE TABLE #RoutePlan
(
      ITM_CD VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , ROUT_TYPE CHAR(1) COLLATE DATABASE_DEFAULT NOT NULL
    , PLAN_ROUT_SEQ INT NOT NULL
    , ROUT_CD VARCHAR(10) COLLATE DATABASE_DEFAULT NOT NULL
    , ROUT_NM VARCHAR(100) COLLATE DATABASE_DEFAULT NOT NULL
    , PROD_CLSS_CD VARCHAR(25) COLLATE DATABASE_DEFAULT NOT NULL
    , PRIMARY KEY (ITM_CD, PLAN_ROUT_SEQ)
    , UNIQUE (ITM_CD, ROUT_CD)
);

WITH RawRoutePlan AS
(
    SELECT
          I.ITM_CD
        , I.ITM_NM
        , I.ROUT_TYPE
        , V.STAGE_ORDER
        , V.ROUT_CD
        , V.ROUT_NM
    FROM #ItemPlan I
    CROSS JOIN
    (
        VALUES
          (10, '110', N'절단',   'ABC')
        , (20, '200', N'프레스', 'ABC')
        , (30, '650', N'가공',   'BC')
        , (40, '500', N'용접',   'C')
        , (50, '710', N'검사',   'ABC')
        , (60, '720', N'포장',   'ABC')
    ) V(STAGE_ORDER, ROUT_CD, ROUT_NM, APPLY_TYPE)
    WHERE CHARINDEX(I.ROUT_TYPE, V.APPLY_TYPE) > 0
)
INSERT INTO #RoutePlan
(
      ITM_CD
    , ITM_NM
    , ROUT_TYPE
    , PLAN_ROUT_SEQ
    , ROUT_CD
    , ROUT_NM
    , PROD_CLSS_CD
)
SELECT
      ITM_CD
    , ITM_NM
    , ROUT_TYPE
    , ROW_NUMBER() OVER (PARTITION BY ITM_CD ORDER BY STAGE_ORDER)
    , ROUT_CD
    , ROUT_NM
    , @PROD_CLSS_CD
FROM RawRoutePlan;

IF (SELECT COUNT(*) FROM #RoutePlan) <> 100
    THROW 52018, '생성된 품목 라우팅 계획이 100건이 아닙니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM #ItemPlan I
      LEFT JOIN #RoutePlan P
        ON P.ITM_CD = I.ITM_CD
     GROUP BY I.ITM_CD, I.EXPECTED_ROUT_CNT
    HAVING COUNT(P.ROUT_CD) <> I.EXPECTED_ROUT_CNT
       OR MIN(P.PLAN_ROUT_SEQ) <> 1
       OR MAX(P.PLAN_ROUT_SEQ) <> I.EXPECTED_ROUT_CNT
       OR COUNT(DISTINCT P.PLAN_ROUT_SEQ) <> I.EXPECTED_ROUT_CNT
       OR COUNT(DISTINCT P.ROUT_CD) <> I.EXPECTED_ROUT_CNT
)
    THROW 52019, '품목별 라우팅 계획 순서 또는 건수 검증에 실패했습니다.', 1;

DECLARE @RouteResult TABLE
(
      RESULT INT
    , MESSAGE VARCHAR(500) COLLATE DATABASE_DEFAULT
);

DECLARE @ItemRouteResult TABLE
(
      RTN_CD VARCHAR(20) COLLATE DATABASE_DEFAULT
    , RTN_MSG VARCHAR(500) COLLATE DATABASE_DEFAULT
    , ITM_CD VARCHAR(50) COLLATE DATABASE_DEFAULT
    , ROUT_CD VARCHAR(50) COLLATE DATABASE_DEFAULT
    , ROUT_SEQ INT
    , ROUT_ITM_CD VARCHAR(200) COLLATE DATABASE_DEFAULT
);

BEGIN TRY
    BEGIN TRAN;

    /* 1. 신규 공정 마스터 4건 */
    DECLARE
          @ROUT_CD VARCHAR(50)
        , @ROUT_NM VARCHAR(200)
        , @ROUT_ORD_SEQ INT
        , @LOC_CD VARCHAR(50)
        , @ROUT_RMK VARCHAR(500)
        , @RESULT INT
        , @MESSAGE VARCHAR(500);

    DECLARE route_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT ROUT_CD, ROUT_NM, ROUT_ORD_SEQ, LOC_CD, ROUT_RMK
          FROM #NewRoute
         ORDER BY ROUT_ORDER;

    OPEN route_cursor;
    FETCH NEXT FROM route_cursor INTO
        @ROUT_CD, @ROUT_NM, @ROUT_ORD_SEQ, @LOC_CD, @ROUT_RMK;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        DELETE FROM @RouteResult;

        INSERT INTO @RouteResult (RESULT, MESSAGE)
        EXEC dbo.SP_CD_ROUT_INSERT
             @ROUT_ORD_SEQ = @ROUT_ORD_SEQ
           , @ROUT_CD = @ROUT_CD
           , @ROUT_NM = @ROUT_NM
           , @LOC_CD = @LOC_CD
           , @ROUT_RMK = @ROUT_RMK
           , @LOGIN_USR_ID = @LOGIN_USR_ID
           , @CHNL_CD = @CHNL_CD;

        SELECT TOP (1)
               @RESULT = RESULT
             , @MESSAGE = MESSAGE
          FROM @RouteResult;

        IF ISNULL(@RESULT, 0) <> 1
            THROW 52020, '신규 공정 마스터 등록에 실패했습니다.', 1;

        FETCH NEXT FROM route_cursor INTO
            @ROUT_CD, @ROUT_NM, @ROUT_ORD_SEQ, @LOC_CD, @ROUT_RMK;
    END;

    CLOSE route_cursor;
    DEALLOCATE route_cursor;

    /* 2. 품목별 라우팅 100건 */
    DECLARE
          @ITM_CD VARCHAR(50)
        , @PLAN_ROUT_SEQ INT
        , @RTN_CD VARCHAR(20)
        , @RTN_MSG VARCHAR(500)
        , @RETURNED_ROUT_SEQ INT;

    DECLARE item_route_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT ITM_CD, PLAN_ROUT_SEQ, ROUT_CD
          FROM #RoutePlan
         ORDER BY ITM_CD, PLAN_ROUT_SEQ;

    OPEN item_route_cursor;
    FETCH NEXT FROM item_route_cursor INTO
        @ITM_CD, @PLAN_ROUT_SEQ, @ROUT_CD;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        DELETE FROM @ItemRouteResult;

        INSERT INTO @ItemRouteResult
        (
            RTN_CD, RTN_MSG, ITM_CD, ROUT_CD, ROUT_SEQ, ROUT_ITM_CD
        )
        EXEC dbo.SP_CD_ITM_ROUT_INS
             @CHNL_CD = @CHNL_CD
           , @ITM_CD = @ITM_CD
           , @ROUT_CD = @ROUT_CD
           , @PROD_CLSS_CD = @PROD_CLSS_CD
           , @LOGIN_USR_ID = @LOGIN_USR_ID;

        SELECT TOP (1)
               @RTN_CD = RTN_CD
             , @RTN_MSG = RTN_MSG
             , @RETURNED_ROUT_SEQ = ROUT_SEQ
          FROM @ItemRouteResult;

        IF ISNULL(@RTN_CD, '0') <> '1'
            THROW 52021, '품목 라우팅 등록에 실패했습니다.', 1;

        IF ISNULL(@RETURNED_ROUT_SEQ, 0) <> @PLAN_ROUT_SEQ
            THROW 52022, '품목 라우팅 순번이 계획과 다르게 생성되었습니다.', 1;

        FETCH NEXT FROM item_route_cursor INTO
            @ITM_CD, @PLAN_ROUT_SEQ, @ROUT_CD;
    END;

    CLOSE item_route_cursor;
    DEALLOCATE item_route_cursor;

    /* 3. 최종 검증 */
    IF
    (
        SELECT COUNT(*)
          FROM dbo.TB_PROD_ROUT R
          JOIN #NewRoute N
            ON N.ROUT_CD = R.ROUT_CD
           AND N.ROUT_ORD_SEQ = R.ROUT_ORD_SEQ
         WHERE R.CHNL_CD = @CHNL_CD
           AND ISNULL(R.DELT_FLG, 'N') = 'N'
    ) <> 4
        THROW 52030, '신규 공정 마스터 저장 건수가 4건이 아닙니다.', 1;

    IF
    (
        SELECT COUNT(*)
          FROM dbo.TB_PROD_ROUT_ITM_MAP M
          JOIN #ItemPlan I
            ON I.ITM_CD = M.ITM_CD
         WHERE M.CHNL_CD = @CHNL_CD
    ) <> 100
        THROW 52031, '신규 품목 라우팅 저장 건수가 100건이 아닙니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM #ItemPlan I
          JOIN dbo.TB_PROD_ROUT_ITM_MAP M
            ON M.CHNL_CD = @CHNL_CD
           AND M.ITM_CD = I.ITM_CD
         GROUP BY I.ITM_CD, I.EXPECTED_ROUT_CNT
        HAVING COUNT(*) <> I.EXPECTED_ROUT_CNT
           OR MIN(M.ROUT_SEQ) <> 1
           OR MAX(M.ROUT_SEQ) <> I.EXPECTED_ROUT_CNT
           OR COUNT(DISTINCT M.ROUT_SEQ) <> I.EXPECTED_ROUT_CNT
           OR COUNT(DISTINCT M.ROUT_CD) <> I.EXPECTED_ROUT_CNT
    )
        THROW 52032, '품목별 공정 건수 또는 연속 순번 검증에 실패했습니다.', 1;

    IF EXISTS
    (
        SELECT ITM_CD, PLAN_ROUT_SEQ, ROUT_CD, PROD_CLSS_CD
          FROM #RoutePlan
        EXCEPT
        SELECT M.ITM_CD, CONVERT(INT, M.ROUT_SEQ), M.ROUT_CD, M.PROD_CLSS_CD
          FROM dbo.TB_PROD_ROUT_ITM_MAP M
          JOIN #ItemPlan I
            ON I.ITM_CD = M.ITM_CD
         WHERE M.CHNL_CD = @CHNL_CD
    )
    OR EXISTS
    (
        SELECT M.ITM_CD, CONVERT(INT, M.ROUT_SEQ), M.ROUT_CD, M.PROD_CLSS_CD
          FROM dbo.TB_PROD_ROUT_ITM_MAP M
          JOIN #ItemPlan I
            ON I.ITM_CD = M.ITM_CD
         WHERE M.CHNL_CD = @CHNL_CD
        EXCEPT
        SELECT ITM_CD, PLAN_ROUT_SEQ, ROUT_CD, PROD_CLSS_CD
          FROM #RoutePlan
    )
        THROW 52033, '실제 품목 라우팅이 계획한 공정 구성과 일치하지 않습니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM dbo.TB_PROD_ROUT_ITM_MAP M
          JOIN #ItemPlan I
            ON I.ITM_CD = M.ITM_CD
          LEFT JOIN dbo.TB_PROD_ROUT R
            ON R.CHNL_CD = M.CHNL_CD
           AND R.ROUT_CD = M.ROUT_CD
         WHERE M.CHNL_CD = @CHNL_CD
           AND
           (
               R.ROUT_CD IS NULL
               OR ISNULL(R.DELT_FLG, 'N') <> 'N'
               OR M.PROD_CLSS_CD <> @PROD_CLSS_CD
               OR M.ROUT_ITM_CD IS NULL
           )
    )
        THROW 52034, '비활성 공정, 생산구분 또는 공정품목코드 검증에 실패했습니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN #ItemPlan P
            ON P.ITM_CD = L.ITM_CD
         WHERE L.CHNL_CD = @CHNL_CD
    )
        THROW 52035, '라우팅 등록 중 대상 품목 작업지시가 생성되었습니다.', 1;

    /* 신규 공정 */
    SELECT
          R.ROUT_CD
        , R.ROUT_NM
        , R.ROUT_ORD_SEQ
        , R.LOC_CD
      FROM dbo.TB_PROD_ROUT R
      JOIN #NewRoute N
        ON N.ROUT_CD = R.ROUT_CD
     WHERE R.CHNL_CD = @CHNL_CD
     ORDER BY R.ROUT_ORD_SEQ;

    /* 품목별 라우팅 */
    SELECT
          M.ITM_CD
        , I.ITM_NM
        , M.ROUT_SEQ
        , M.ROUT_CD
        , R.ROUT_NM
        , M.PROD_CLSS_CD
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN #ItemPlan I
        ON I.ITM_CD = M.ITM_CD
      JOIN dbo.TB_PROD_ROUT R
        ON R.CHNL_CD = M.CHNL_CD
       AND R.ROUT_CD = M.ROUT_CD
     WHERE M.CHNL_CD = @CHNL_CD
     ORDER BY M.ITM_CD, M.ROUT_SEQ;

    /* 요약 */
    SELECT
          4 AS NEW_ROUT_CNT
        , COUNT(*) AS ROUT_MAP_CNT
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN #ItemPlan I
        ON I.ITM_CD = M.ITM_CD
     WHERE M.CHNL_CD = @CHNL_CD;

    IF @APPLY = 1
    BEGIN
        COMMIT;
        SELECT
              'COMMIT' AS EXECUTION_RESULT
            , '공정 마스터 4건과 품목 라우팅 100건이 반영되었습니다.' AS RESULT_MESSAGE;
    END
    ELSE
    BEGIN
        ROLLBACK;
        SELECT
              'ROLLBACK' AS EXECUTION_RESULT
            , '@APPLY=0이므로 모든 생성 데이터가 롤백되었습니다.' AS RESULT_MESSAGE;
    END;
END TRY
BEGIN CATCH
    SELECT
          ERROR_NUMBER() AS ERROR_NUMBER
        , ERROR_MESSAGE() AS ERROR_MESSAGE
        , ERROR_PROCEDURE() AS ERROR_PROCEDURE
        , ERROR_LINE() AS ERROR_LINE;

    IF CURSOR_STATUS('local', 'route_cursor') >= 0
        CLOSE route_cursor;

    IF CURSOR_STATUS('local', 'route_cursor') > -3
        DEALLOCATE route_cursor;

    IF CURSOR_STATUS('local', 'item_route_cursor') >= 0
        CLOSE item_route_cursor;

    IF CURSOR_STATUS('local', 'item_route_cursor') > -3
        DEALLOCATE item_route_cursor;

    IF @@TRANCOUNT > 0
        ROLLBACK;

    THROW;
END CATCH;
