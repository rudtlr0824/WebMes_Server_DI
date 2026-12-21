USE [KSTD];

SET NOCOUNT ON;
SET XACT_ABORT ON;

/*
    C250915-SY 프레스 가공업체 주문생산 작업지시 테스트데이터

    생성 범위
    - 2026년 10월 프레스 테스트 수주마스터: 30건
    - 대상 수주디테일: 225건
    - 수주디테일 1건당 작업지시 1건: 225건

    등록 방식
    - dbo.SP_MAN_PROD_ORDER_DTL_INS를 225회 개별 호출한다.
    - LOT_DIV_NO는 프로시저 내부 dbo.FF_PROD_WO_ANP_CRT 결과를 사용한다.
    - TB_PROD_LOT_DIV 및 공정추적 테이블에 직접 INSERT하지 않는다.

    일정 기준
    - 납기일은 기존 주문생산 조회 프로시저와 동일하게 TB_SL_RLSE.DUE_DT를 우선 사용한다.
    - DUE_DT가 NULL인 경우 DUE_FX_DT, IN_REQ_DT 순서로 보완한다.
    - 생산계획일은 수주일 이후 1~3번째 평일로 결정론적으로 배정한다.
    - 완료예정일은 생산계획일 이후 1~3번째 평일로 배정하되 납기 평일을 넘지 않는다.
    - RAND()를 사용하지 않으므로 Dry Run과 실제 반영 시 계획값이 동일하다.

    교대 기준
    - ROW_NO가 5의 배수이면 N, 나머지는 D이다.
    - 주간 D: 180건, 야간 N: 45건

    안전장치
    - 기본값 @APPLY = 0: 프로시저와 트리거를 실제 실행하고 최종 검증 후 전체 ROLLBACK
    - 기존 수주/라우팅/공정/작업지시는 수정하거나 삭제하지 않는다.
    - 대상 수주디테일 중 기존 작업지시가 하나라도 있으면 전체 실행을 중단한다.
*/

DROP TABLE IF EXISTS #WorkOrderPlan;
DROP TABLE IF EXISTS #DayOffset;

DECLARE @APPLY BIT = 0;
DECLARE @CHNL_CD VARCHAR(25) = 'C250915-SY';
DECLARE @LOGIN_USR_ID VARCHAR(20) = 'SY';
DECLARE @WRK_MAN_CD VARCHAR(20) = 'SY';
DECLARE @MM_RMK VARCHAR(2000) = N'프레스 주문생산 테스트데이터';

IF DB_NAME() <> 'KSTD'
    THROW 53000, 'KSTD 데이터베이스에서만 실행할 수 있습니다.', 1;

IF @CHNL_CD <> 'C250915-SY'
    THROW 53001, 'CHNL_CD는 C250915-SY로 고정해야 합니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_USR
     WHERE CHNL_CD = @CHNL_CD
       AND USR_ID = @LOGIN_USR_ID
       AND ISNULL(DELT_FLG, 'N') <> 'Y'
)
    THROW 53002, '등록 사용자 SY를 확인할 수 없습니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_USR
     WHERE CHNL_CD = @CHNL_CD
       AND USR_ID = @WRK_MAN_CD
       AND ISNULL(DELT_FLG, 'N') <> 'Y'
)
    THROW 53003, '작업담당자 SY를 확인할 수 없습니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM sys.triggers
     WHERE name = 'IUD_TB_PROD_LOT_DIV'
       AND parent_id = OBJECT_ID('dbo.TB_PROD_LOT_DIV')
       AND is_disabled = 0
)
    THROW 53004, 'IUD_TB_PROD_LOT_DIV 트리거가 없거나 비활성 상태입니다.', 1;

CREATE TABLE #DayOffset
(
    DAY_OFFSET INT NOT NULL PRIMARY KEY
);

INSERT INTO #DayOffset (DAY_OFFSET)
VALUES
 (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)
,(10),(11),(12),(13),(14),(15),(16),(17),(18),(19)
,(20),(21),(22),(23),(24),(25),(26),(27),(28),(29)
,(30),(31),(32),(33),(34),(35),(36),(37),(38),(39)
,(40);

CREATE TABLE #WorkOrderPlan
(
      ROW_NO INT NOT NULL
    , SL_RLSE_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , SL_RLSE_SEQ INT NOT NULL
    , SL_RLSE_DT DATE NOT NULL
    , ITM_CD VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , SL_ITM_QTY NUMERIC(18, 3) NOT NULL
    , DUE_DT DATE NOT NULL
    , PROD_PLN_DT DATE NOT NULL
    , MAKE_END_DT DATE NOT NULL
    , DY_NGT_FLG VARCHAR(1) COLLATE DATABASE_DEFAULT NOT NULL
    , WRK_MAN_CD VARCHAR(20) COLLATE DATABASE_DEFAULT NOT NULL
    , MM_RMK VARCHAR(2000) COLLATE DATABASE_DEFAULT NOT NULL
    , ROUT_CNT INT NOT NULL
    , PRIMARY KEY (SL_RLSE_NO, SL_RLSE_SEQ)
    , UNIQUE (ROW_NO)
);

WITH TargetSales AS
(
    SELECT
          CONVERT
          (
              INT,
              ROW_NUMBER() OVER
              (
                  ORDER BY D.SL_RLSE_NO, D.SL_RLSE_SEQ
              )
          ) AS ROW_NO
        , D.SL_RLSE_NO
        , CONVERT(INT, D.SL_RLSE_SEQ) AS SL_RLSE_SEQ
        , CONVERT(DATE, M.SL_RLSE_DT) AS SL_RLSE_DT
        , D.SL_ITM_CD AS ITM_CD
        , I.ITM_NM
        , CONVERT(NUMERIC(18, 3), D.SL_ITM_QTY) AS SL_ITM_QTY
        , CONVERT
          (
              DATE,
              COALESCE(M.DUE_DT, M.DUE_FX_DT, D.IN_REQ_DT)
          ) AS DUE_DT
    FROM dbo.TB_SL_RLSE M
    JOIN dbo.TB_SL_RLSE_DTL D
      ON D.CHNL_CD = M.CHNL_CD
     AND D.SL_RLSE_NO = M.SL_RLSE_NO
    JOIN dbo.TB_CD_ITM I
      ON I.CHNL_CD = D.CHNL_CD
     AND I.ITM_CD = D.SL_ITM_CD
    WHERE M.CHNL_CD = @CHNL_CD
      AND M.SL_RLSE_DT >= '2026-10-01'
      AND M.SL_RLSE_DT <  '2026-11-01'
      AND M.SL_CO_CD LIKE 'PRS-C%'
      AND M.SL_RMK LIKE N'프레스 수주 테스트데이터 | 2026-10 | 계획번호 %'
      AND D.SL_ITM_CD LIKE 'PRD-PRS-%'
), ProductionPlan AS
(
    SELECT
          T.*
        , P.PROD_PLN_DT
    FROM TargetSales T
    CROSS APPLY
    (
        SELECT PROD_WORK_DT AS PROD_PLN_DT
        FROM
        (
            SELECT
                  DATEADD(DAY, O.DAY_OFFSET, T.SL_RLSE_DT) AS PROD_WORK_DT
                , ROW_NUMBER() OVER (ORDER BY O.DAY_OFFSET) AS BUSINESS_DAY_NO
            FROM #DayOffset O
            WHERE O.DAY_OFFSET > 0
              AND DATEDIFF
                  (
                      DAY,
                      '1900-01-01',
                      DATEADD(DAY, O.DAY_OFFSET, T.SL_RLSE_DT)
                  ) % 7 BETWEEN 0 AND 4
        ) X
        WHERE X.BUSINESS_DAY_NO = 1 + ((T.ROW_NO - 1) % 3)
    ) P
), CompletionPlan AS
(
    SELECT
          P.*
        , C.DESIRED_MAKE_END_DT
        , D.DUE_BUSINESS_DT
    FROM ProductionPlan P
    CROSS APPLY
    (
        SELECT MAKE_WORK_DT AS DESIRED_MAKE_END_DT
        FROM
        (
            SELECT
                  DATEADD(DAY, O.DAY_OFFSET, P.PROD_PLN_DT) AS MAKE_WORK_DT
                , ROW_NUMBER() OVER (ORDER BY O.DAY_OFFSET) AS BUSINESS_DAY_NO
            FROM #DayOffset O
            WHERE O.DAY_OFFSET > 0
              AND DATEDIFF
                  (
                      DAY,
                      '1900-01-01',
                      DATEADD(DAY, O.DAY_OFFSET, P.PROD_PLN_DT)
                  ) % 7 BETWEEN 0 AND 4
        ) X
        WHERE X.BUSINESS_DAY_NO = 1 + ((P.ROW_NO * 2) % 3)
    ) C
    CROSS APPLY
    (
        SELECT TOP (1)
               DATEADD(DAY, -O.DAY_OFFSET, P.DUE_DT) AS DUE_BUSINESS_DT
          FROM #DayOffset O
         WHERE DATEDIFF
               (
                   DAY,
                   '1900-01-01',
                   DATEADD(DAY, -O.DAY_OFFSET, P.DUE_DT)
               ) % 7 BETWEEN 0 AND 4
         ORDER BY O.DAY_OFFSET
    ) D
)
INSERT INTO #WorkOrderPlan
(
      ROW_NO
    , SL_RLSE_NO
    , SL_RLSE_SEQ
    , SL_RLSE_DT
    , ITM_CD
    , ITM_NM
    , SL_ITM_QTY
    , DUE_DT
    , PROD_PLN_DT
    , MAKE_END_DT
    , DY_NGT_FLG
    , WRK_MAN_CD
    , MM_RMK
    , ROUT_CNT
)
SELECT
      C.ROW_NO
    , C.SL_RLSE_NO
    , C.SL_RLSE_SEQ
    , C.SL_RLSE_DT
    , C.ITM_CD
    , C.ITM_NM
    , C.SL_ITM_QTY
    , C.DUE_DT
    , C.PROD_PLN_DT
    , CASE
          WHEN C.DESIRED_MAKE_END_DT <= C.DUE_BUSINESS_DT
          THEN C.DESIRED_MAKE_END_DT
          ELSE C.DUE_BUSINESS_DT
      END AS MAKE_END_DT
    , CASE WHEN C.ROW_NO % 5 = 0 THEN 'N' ELSE 'D' END
    , @WRK_MAN_CD
    , @MM_RMK
    ,
      (
          SELECT COUNT(*)
            FROM dbo.TB_PROD_ROUT_ITM_MAP RM
            JOIN dbo.TB_PROD_ROUT R
              ON R.CHNL_CD = RM.CHNL_CD
             AND R.ROUT_CD = RM.ROUT_CD
           WHERE RM.CHNL_CD = @CHNL_CD
             AND RM.ITM_CD = C.ITM_CD
             AND ISNULL(R.DELT_FLG, 'N') = 'N'
      ) AS ROUT_CNT
FROM CompletionPlan C;

/* 대상 수주 검증 */
IF (SELECT COUNT(DISTINCT SL_RLSE_NO) FROM #WorkOrderPlan) <> 30
    THROW 53010, '대상 수주마스터 건수가 30건이 아닙니다.', 1;

IF (SELECT COUNT(*) FROM #WorkOrderPlan) <> 225
    THROW 53011, '대상 수주디테일 건수가 225건이 아닙니다.', 1;

IF (SELECT COUNT(DISTINCT ITM_CD) FROM #WorkOrderPlan) <> 20
    THROW 53012, '대상 품목 건수가 20건이 아닙니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM #WorkOrderPlan
     WHERE SL_ITM_QTY IS NULL
        OR SL_ITM_QTY <= 0
        OR DUE_DT IS NULL
)
    THROW 53013, '수주수량 또는 납기일이 유효하지 않은 대상이 있습니다.', 1;

/* 기존 작업지시가 하나라도 있으면 일부 추가하지 않고 중단 */
IF EXISTS
(
    SELECT 1
      FROM #WorkOrderPlan P
      JOIN dbo.TB_PROD_LOT_DIV L
        ON L.CHNL_CD = @CHNL_CD
       AND L.ORD_NO = P.SL_RLSE_NO
       AND L.ORD_SEQ = P.SL_RLSE_SEQ
)
    THROW 53014, '대상 수주디테일에 기존 작업지시가 존재합니다.', 1;

/* 품목 라우팅 100건 및 활성 공정 검증 */
IF
(
    SELECT COUNT(*)
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN
      (
          SELECT DISTINCT ITM_CD
            FROM #WorkOrderPlan
      ) I
        ON I.ITM_CD = M.ITM_CD
     WHERE M.CHNL_CD = @CHNL_CD
) <> 100
    THROW 53015, '대상 20개 품목의 라우팅 매핑이 100건이 아닙니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN
      (
          SELECT DISTINCT ITM_CD
            FROM #WorkOrderPlan
      ) I
        ON I.ITM_CD = M.ITM_CD
      LEFT JOIN dbo.TB_PROD_ROUT R
        ON R.CHNL_CD = M.CHNL_CD
       AND R.ROUT_CD = M.ROUT_CD
     WHERE M.CHNL_CD = @CHNL_CD
       AND
       (
           R.ROUT_CD IS NULL
           OR ISNULL(R.DELT_FLG, 'N') <> 'N'
           OR M.ROUT_SEQ IS NULL
           OR M.ROUT_ITM_CD IS NULL
       )
)
    THROW 53016, '존재하지 않거나 비활성인 공정 또는 잘못된 라우팅 매핑이 있습니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM
      (
          SELECT
                M.ITM_CD
              , COUNT(*) AS ROUT_CNT
              , MIN(M.ROUT_SEQ) AS MIN_ROUT_SEQ
              , MAX(M.ROUT_SEQ) AS MAX_ROUT_SEQ
              , COUNT(DISTINCT M.ROUT_SEQ) AS DISTINCT_SEQ_CNT
              , COUNT(DISTINCT M.ROUT_CD) AS DISTINCT_ROUT_CNT
            FROM dbo.TB_PROD_ROUT_ITM_MAP M
            JOIN
            (
                SELECT DISTINCT ITM_CD
                  FROM #WorkOrderPlan
            ) I
              ON I.ITM_CD = M.ITM_CD
           WHERE M.CHNL_CD = @CHNL_CD
           GROUP BY M.ITM_CD
      ) X
     WHERE X.ROUT_CNT NOT IN (4, 5, 6)
        OR X.MIN_ROUT_SEQ <> 1
        OR X.MAX_ROUT_SEQ <> X.ROUT_CNT
        OR X.DISTINCT_SEQ_CNT <> X.ROUT_CNT
        OR X.DISTINCT_ROUT_CNT <> X.ROUT_CNT
)
    THROW 53017, '품목별 라우팅 건수 또는 연속 순번 검증에 실패했습니다.', 1;

/* A/B/C 공정순서 자체를 검증 */
IF EXISTS
(
    SELECT 1
      FROM dbo.TB_PROD_ROUT_ITM_MAP M
      JOIN
      (
          SELECT DISTINCT ITM_CD, ROUT_CNT
            FROM #WorkOrderPlan
      ) I
        ON I.ITM_CD = M.ITM_CD
     WHERE M.CHNL_CD = @CHNL_CD
       AND
       (
           (M.ROUT_SEQ = 1 AND M.ROUT_CD <> '110')
           OR (M.ROUT_SEQ = 2 AND M.ROUT_CD <> '200')
           OR (I.ROUT_CNT = 4 AND M.ROUT_SEQ = 3 AND M.ROUT_CD <> '710')
           OR (I.ROUT_CNT = 4 AND M.ROUT_SEQ = 4 AND M.ROUT_CD <> '720')
           OR (I.ROUT_CNT IN (5, 6) AND M.ROUT_SEQ = 3 AND M.ROUT_CD <> '650')
           OR (I.ROUT_CNT = 5 AND M.ROUT_SEQ = 4 AND M.ROUT_CD <> '710')
           OR (I.ROUT_CNT = 5 AND M.ROUT_SEQ = 5 AND M.ROUT_CD <> '720')
           OR (I.ROUT_CNT = 6 AND M.ROUT_SEQ = 4 AND M.ROUT_CD <> '500')
           OR (I.ROUT_CNT = 6 AND M.ROUT_SEQ = 5 AND M.ROUT_CD <> '710')
           OR (I.ROUT_CNT = 6 AND M.ROUT_SEQ = 6 AND M.ROUT_CD <> '720')
       )
)
    THROW 53018, '품목 라우팅의 절단/프레스/가공/용접/검사/포장 순서가 계획과 다릅니다.', 1;

/* 일정 및 교대 검증 */
IF EXISTS
(
    SELECT 1
      FROM #WorkOrderPlan
     WHERE SL_RLSE_DT >= PROD_PLN_DT
        OR PROD_PLN_DT >= MAKE_END_DT
        OR MAKE_END_DT > DUE_DT
        OR DATEDIFF(DAY, '1900-01-01', PROD_PLN_DT) % 7 NOT BETWEEN 0 AND 4
        OR DATEDIFF(DAY, '1900-01-01', MAKE_END_DT) % 7 NOT BETWEEN 0 AND 4
)
    THROW 53019, '생산계획일, 완료예정일 또는 납기일 검증에 실패했습니다.', 1;

IF (SELECT COUNT(*) FROM #WorkOrderPlan WHERE DY_NGT_FLG = 'D') <> 180
    THROW 53020, '주간 작업지시 계획이 180건이 아닙니다.', 1;

IF (SELECT COUNT(*) FROM #WorkOrderPlan WHERE DY_NGT_FLG = 'N') <> 45
    THROW 53021, '야간 작업지시 계획이 45건이 아닙니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM #WorkOrderPlan
     WHERE DY_NGT_FLG NOT IN ('D', 'N')
        OR WRK_MAN_CD <> @WRK_MAN_CD
        OR MM_RMK <> @MM_RMK
)
    THROW 53022, '교대, 작업담당자 또는 테스트 비고 검증에 실패했습니다.', 1;

DECLARE @ExpectedStepCnt INT =
(
    SELECT SUM(ROUT_CNT)
      FROM #WorkOrderPlan
);

DECLARE @ExpectedJoinCnt INT =
(
    SELECT SUM(ROUT_CNT - 1)
      FROM #WorkOrderPlan
);

IF @ExpectedStepCnt <> 1110
    THROW 53023, '예상 STEP 생성 건수가 1110건이 아닙니다.', 1;

IF @ExpectedJoinCnt <> 885
    THROW 53024, '예상 JOIN 생성 건수가 885건이 아닙니다.', 1;

DECLARE @WorkOrderResult TABLE
(
      RTN_CD VARCHAR(20) COLLATE DATABASE_DEFAULT
    , RTN_MSG VARCHAR(500) COLLATE DATABASE_DEFAULT
    , LOT_DIV_NO VARCHAR(50) COLLATE DATABASE_DEFAULT
    , SL_RLSE_SEQ INT
);

DECLARE @CreatedWorkOrder TABLE
(
      SL_RLSE_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , SL_RLSE_SEQ INT NOT NULL
    , ITM_CD VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , LOT_DIV_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , LOT_DIV_SEQ INT NOT NULL
    , LOT_DIV_QTY NUMERIC(18, 3) NOT NULL
    , PROD_PLN_DT DATE NOT NULL
    , MAKE_END_DT DATE NOT NULL
    , DY_NGT_FLG VARCHAR(1) COLLATE DATABASE_DEFAULT NOT NULL
    , PRIMARY KEY (SL_RLSE_NO, SL_RLSE_SEQ)
    , UNIQUE (LOT_DIV_NO, LOT_DIV_SEQ)
);

BEGIN TRY
    BEGIN TRAN;

    DECLARE
          @SL_RLSE_NO VARCHAR(50)
        , @SL_RLSE_SEQ INT
        , @ITM_CD VARCHAR(50)
        , @LOT_DIV_QTY NUMERIC(18, 3)
        , @MAKE_END_DT DATE
        , @PROD_PLN_DT DATE
        , @DY_NGT_FLG VARCHAR(1)
        , @RTN_CD VARCHAR(20)
        , @RTN_MSG VARCHAR(500)
        , @LOT_DIV_NO VARCHAR(50)
        , @RETURNED_SL_RLSE_SEQ INT
        , @LOT_DIV_SEQ INT
        , @CREATED_ROW_CNT INT;

    DECLARE work_order_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT
              SL_RLSE_NO
            , SL_RLSE_SEQ
            , ITM_CD
            , SL_ITM_QTY
            , MAKE_END_DT
            , PROD_PLN_DT
            , DY_NGT_FLG
          FROM #WorkOrderPlan
         ORDER BY SL_RLSE_NO, SL_RLSE_SEQ;

    OPEN work_order_cursor;
    FETCH NEXT FROM work_order_cursor INTO
        @SL_RLSE_NO,
        @SL_RLSE_SEQ,
        @ITM_CD,
        @LOT_DIV_QTY,
        @MAKE_END_DT,
        @PROD_PLN_DT,
        @DY_NGT_FLG;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        DELETE FROM @WorkOrderResult;

        INSERT INTO @WorkOrderResult
        (
            RTN_CD, RTN_MSG, LOT_DIV_NO, SL_RLSE_SEQ
        )
        EXEC dbo.SP_MAN_PROD_ORDER_DTL_INS
             @CHNL_CD = @CHNL_CD
           , @SL_RLSE_NO = @SL_RLSE_NO
           , @SL_RLSE_SEQ = @SL_RLSE_SEQ
           , @ITM_CD = @ITM_CD
           , @LOT_DIV_QTY = @LOT_DIV_QTY
           , @MM_RMK = @MM_RMK
           , @WRK_MAN_CD = @WRK_MAN_CD
           , @LOGIN_USR_ID = @LOGIN_USR_ID
           , @MAKE_END_DT = @MAKE_END_DT
           , @DY_NGT_FLG = @DY_NGT_FLG
           , @PROD_PLN_DT = @PROD_PLN_DT;

        SELECT TOP (1)
               @RTN_CD = RTN_CD
             , @RTN_MSG = RTN_MSG
             , @LOT_DIV_NO = LOT_DIV_NO
             , @RETURNED_SL_RLSE_SEQ = SL_RLSE_SEQ
          FROM @WorkOrderResult;

        IF ISNULL(@RTN_CD, '0') <> '1'
           OR @LOT_DIV_NO IS NULL
           OR @RETURNED_SL_RLSE_SEQ <> @SL_RLSE_SEQ
            THROW 53030, '작업지시 등록 프로시저 반환값 검증에 실패했습니다.', 1;

        SELECT
              @CREATED_ROW_CNT = COUNT(*)
            , @LOT_DIV_SEQ = MAX(LOT_DIV_SEQ)
          FROM dbo.TB_PROD_LOT_DIV
         WHERE CHNL_CD = @CHNL_CD
           AND LOT_DIV_NO = @LOT_DIV_NO
           AND ORD_NO = @SL_RLSE_NO
           AND ORD_SEQ = @SL_RLSE_SEQ
           AND ITM_CD = @ITM_CD
           AND LOT_DIV_RMK = @MM_RMK;

        IF @CREATED_ROW_CNT <> 1 OR @LOT_DIV_SEQ IS NULL
            THROW 53031, '등록 직후 작업지시 1건 증가 검증에 실패했습니다.', 1;

        INSERT INTO @CreatedWorkOrder
        (
              SL_RLSE_NO
            , SL_RLSE_SEQ
            , ITM_CD
            , LOT_DIV_NO
            , LOT_DIV_SEQ
            , LOT_DIV_QTY
            , PROD_PLN_DT
            , MAKE_END_DT
            , DY_NGT_FLG
        )
        VALUES
        (
              @SL_RLSE_NO
            , @SL_RLSE_SEQ
            , @ITM_CD
            , @LOT_DIV_NO
            , @LOT_DIV_SEQ
            , @LOT_DIV_QTY
            , @PROD_PLN_DT
            , @MAKE_END_DT
            , @DY_NGT_FLG
        );

        FETCH NEXT FROM work_order_cursor INTO
            @SL_RLSE_NO,
            @SL_RLSE_SEQ,
            @ITM_CD,
            @LOT_DIV_QTY,
            @MAKE_END_DT,
            @PROD_PLN_DT,
            @DY_NGT_FLG;
    END;

    CLOSE work_order_cursor;
    DEALLOCATE work_order_cursor;

    /* 작업지시 최종 검증 */
    IF (SELECT COUNT(*) FROM @CreatedWorkOrder) <> 225
        THROW 53040, '생성된 작업지시 추적 건수가 225건이 아닙니다.', 1;

    IF
    (
        SELECT COUNT(*)
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = L.LOT_DIV_NO
           AND C.LOT_DIV_SEQ = L.LOT_DIV_SEQ
         WHERE L.CHNL_CD = @CHNL_CD
    ) <> 225
        THROW 53041, 'TB_PROD_LOT_DIV 작업지시 생성 건수가 225건이 아닙니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = L.LOT_DIV_NO
           AND C.LOT_DIV_SEQ = L.LOT_DIV_SEQ
          JOIN #WorkOrderPlan P
            ON P.SL_RLSE_NO = C.SL_RLSE_NO
           AND P.SL_RLSE_SEQ = C.SL_RLSE_SEQ
         WHERE L.CHNL_CD <> @CHNL_CD
            OR L.ORD_NO <> P.SL_RLSE_NO
            OR L.ORD_SEQ <> P.SL_RLSE_SEQ
            OR L.PROD_ORD_NO <> P.SL_RLSE_NO
            OR L.ITM_CD <> P.ITM_CD
            OR L.LOT_DIV_QTY <> P.SL_ITM_QTY
            OR CONVERT(DATE, L.PROD_PLN_DT) <> P.PROD_PLN_DT
            OR CONVERT(DATE, L.MAKE_END_DT) <> P.MAKE_END_DT
            OR L.DY_NGT_FLG <> P.DY_NGT_FLG
            OR L.WRK_MAN_CD <> @WRK_MAN_CD
            OR L.LOT_DIV_RMK <> @MM_RMK
    )
        THROW 53042, '작업지시와 수주디테일의 키, 품목, 수량 또는 일정이 일치하지 않습니다.', 1;

    IF
    (
        SELECT SUM(SL_ITM_QTY)
          FROM #WorkOrderPlan
    ) <>
    (
        SELECT SUM(L.LOT_DIV_QTY)
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = L.LOT_DIV_NO
           AND C.LOT_DIV_SEQ = L.LOT_DIV_SEQ
         WHERE L.CHNL_CD = @CHNL_CD
    )
        THROW 53043, '전체 수주수량과 작업지시수량 합계가 일치하지 않습니다.', 1;

    IF EXISTS
    (
        SELECT ITM_CD, SUM(SL_ITM_QTY) AS QTY
          FROM #WorkOrderPlan
         GROUP BY ITM_CD
        EXCEPT
        SELECT L.ITM_CD, SUM(L.LOT_DIV_QTY) AS QTY
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = L.LOT_DIV_NO
           AND C.LOT_DIV_SEQ = L.LOT_DIV_SEQ
         WHERE L.CHNL_CD = @CHNL_CD
         GROUP BY L.ITM_CD
    )
    OR EXISTS
    (
        SELECT L.ITM_CD, SUM(L.LOT_DIV_QTY) AS QTY
          FROM dbo.TB_PROD_LOT_DIV L
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = L.LOT_DIV_NO
           AND C.LOT_DIV_SEQ = L.LOT_DIV_SEQ
         WHERE L.CHNL_CD = @CHNL_CD
         GROUP BY L.ITM_CD
        EXCEPT
        SELECT ITM_CD, SUM(SL_ITM_QTY) AS QTY
          FROM #WorkOrderPlan
         GROUP BY ITM_CD
    )
        THROW 53044, '품목별 수주수량과 작업지시수량 합계가 일치하지 않습니다.', 1;

    IF
    (
        SELECT COUNT(*)
          FROM #WorkOrderPlan
         WHERE DY_NGT_FLG = 'D'
    ) <> 180
    OR
    (
        SELECT COUNT(*)
          FROM #WorkOrderPlan
         WHERE DY_NGT_FLG = 'N'
    ) <> 45
        THROW 53045, '최종 주간/야간 작업지시 건수가 180/45건이 아닙니다.', 1;

    /* STEP/JOIN 건수 및 정확한 공정 구성 검증 */
    IF
    (
        SELECT COUNT(*)
          FROM dbo.TB_FPRF_N2ND_STEP_ROUT S
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = S.PROD_ORD_NO
         WHERE S.CHNL_CD = @CHNL_CD
    ) <> @ExpectedStepCnt
        THROW 53046, '공정추적 STEP 총 건수가 예상값과 일치하지 않습니다.', 1;

    IF
    (
        SELECT COUNT(*)
          FROM dbo.TB_FPRF_N2ND_JOIN_ROUT J
          JOIN dbo.TB_FPRF_N2ND_STEP_ROUT S
            ON S.CHNL_CD = J.CHNL_CD
           AND S.PROC_LOT_NO = J.PROC_LOT_NO
          JOIN @CreatedWorkOrder C
            ON C.LOT_DIV_NO = S.PROD_ORD_NO
         WHERE S.CHNL_CD = @CHNL_CD
    ) <> @ExpectedJoinCnt
        THROW 53047, '공정추적 JOIN 총 건수가 예상값과 일치하지 않습니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM @CreatedWorkOrder C
          JOIN #WorkOrderPlan P
            ON P.SL_RLSE_NO = C.SL_RLSE_NO
           AND P.SL_RLSE_SEQ = C.SL_RLSE_SEQ
          OUTER APPLY
          (
              SELECT COUNT(*) AS STEP_CNT
                FROM dbo.TB_FPRF_N2ND_STEP_ROUT S
               WHERE S.CHNL_CD = @CHNL_CD
                 AND S.PROD_ORD_NO = C.LOT_DIV_NO
          ) S
          OUTER APPLY
          (
              SELECT COUNT(*) AS JOIN_CNT
                FROM dbo.TB_FPRF_N2ND_JOIN_ROUT J
                JOIN dbo.TB_FPRF_N2ND_STEP_ROUT SR
                  ON SR.CHNL_CD = J.CHNL_CD
                 AND SR.PROC_LOT_NO = J.PROC_LOT_NO
               WHERE SR.CHNL_CD = @CHNL_CD
                 AND SR.PROD_ORD_NO = C.LOT_DIV_NO
          ) J
         WHERE S.STEP_CNT <> P.ROUT_CNT
            OR J.JOIN_CNT <> P.ROUT_CNT - 1
    )
        THROW 53048, '작업지시별 STEP 또는 JOIN 건수가 품목 라우팅과 일치하지 않습니다.', 1;

    IF EXISTS
    (
        SELECT C.LOT_DIV_NO, M.ROUT_ITM_CD
          FROM @CreatedWorkOrder C
          JOIN dbo.TB_PROD_ROUT_ITM_MAP M
            ON M.CHNL_CD = @CHNL_CD
           AND M.ITM_CD = C.ITM_CD
        EXCEPT
        SELECT C.LOT_DIV_NO, S.ROUT_ITM_CD
          FROM @CreatedWorkOrder C
          JOIN dbo.TB_FPRF_N2ND_STEP_ROUT S
            ON S.CHNL_CD = @CHNL_CD
           AND S.PROD_ORD_NO = C.LOT_DIV_NO
    )
    OR EXISTS
    (
        SELECT C.LOT_DIV_NO, S.ROUT_ITM_CD
          FROM @CreatedWorkOrder C
          JOIN dbo.TB_FPRF_N2ND_STEP_ROUT S
            ON S.CHNL_CD = @CHNL_CD
           AND S.PROD_ORD_NO = C.LOT_DIV_NO
        EXCEPT
        SELECT C.LOT_DIV_NO, M.ROUT_ITM_CD
          FROM @CreatedWorkOrder C
          JOIN dbo.TB_PROD_ROUT_ITM_MAP M
            ON M.CHNL_CD = @CHNL_CD
           AND M.ITM_CD = C.ITM_CD
    )
        THROW 53049, 'STEP 공정 구성이 품목 라우팅 구성과 일치하지 않습니다.', 1;

    /* JOIN이 바로 이전 ROUT_SEQ의 STEP을 부모로 연결하는지 검증 */
    ;WITH StepRoute AS
    (
        SELECT
              C.LOT_DIV_NO
            , CONVERT(INT, M.ROUT_SEQ) AS ROUT_SEQ
            , M.ROUT_ITM_CD
            , S.PROC_LOT_NO
        FROM @CreatedWorkOrder C
        JOIN dbo.TB_PROD_ROUT_ITM_MAP M
          ON M.CHNL_CD = @CHNL_CD
         AND M.ITM_CD = C.ITM_CD
        JOIN dbo.TB_FPRF_N2ND_STEP_ROUT S
          ON S.CHNL_CD = @CHNL_CD
         AND S.PROD_ORD_NO = C.LOT_DIV_NO
         AND S.ROUT_ITM_CD = M.ROUT_ITM_CD
    )
    IF EXISTS
    (
        SELECT 1
          FROM StepRoute CURR
          JOIN StepRoute PREV
            ON PREV.LOT_DIV_NO = CURR.LOT_DIV_NO
           AND PREV.ROUT_SEQ = CURR.ROUT_SEQ - 1
          LEFT JOIN dbo.TB_FPRF_N2ND_JOIN_ROUT J
            ON J.CHNL_CD = @CHNL_CD
           AND J.PROC_LOT_NO = CURR.PROC_LOT_NO
           AND J.PRNT_LOT_NO = PREV.PROC_LOT_NO
           AND J.ROUT_ITM_CD = PREV.ROUT_ITM_CD
         WHERE CURR.ROUT_SEQ > 1
           AND J.PROC_LOT_NO IS NULL
    )
        THROW 53050, 'JOIN의 이전 공정 LOT 연결 순서가 올바르지 않습니다.', 1;

    /* 작업지시 생성 목록 */
    SELECT
          P.SL_RLSE_NO
        , P.SL_RLSE_SEQ
        , P.ITM_CD
        , P.ITM_NM
        , P.SL_ITM_QTY
        , C.LOT_DIV_NO
        , C.LOT_DIV_SEQ
        , C.LOT_DIV_QTY
        , C.PROD_PLN_DT
        , C.MAKE_END_DT
        , C.DY_NGT_FLG
      FROM @CreatedWorkOrder C
      JOIN #WorkOrderPlan P
        ON P.SL_RLSE_NO = C.SL_RLSE_NO
       AND P.SL_RLSE_SEQ = C.SL_RLSE_SEQ
     ORDER BY P.SL_RLSE_NO, P.SL_RLSE_SEQ;

    /* 요약 */
    SELECT
          COUNT(DISTINCT P.SL_RLSE_NO) AS SALES_MASTER_CNT
        , COUNT(*) AS SALES_DETAIL_CNT
        , (SELECT COUNT(*) FROM @CreatedWorkOrder) AS WORK_ORDER_CNT
        , SUM(P.SL_ITM_QTY) AS SALES_QTY
        , (SELECT SUM(LOT_DIV_QTY) FROM @CreatedWorkOrder) AS WORK_ORDER_QTY
        , SUM(CASE WHEN P.DY_NGT_FLG = 'D' THEN 1 ELSE 0 END) AS DAY_CNT
        , SUM(CASE WHEN P.DY_NGT_FLG = 'N' THEN 1 ELSE 0 END) AS NIGHT_CNT
      FROM #WorkOrderPlan P;

    /* 품목별 수량 */
    SELECT
          P.ITM_CD
        , SUM(P.SL_ITM_QTY) AS SALES_QTY
        , SUM(C.LOT_DIV_QTY) AS WORK_ORDER_QTY
      FROM #WorkOrderPlan P
      JOIN @CreatedWorkOrder C
        ON C.SL_RLSE_NO = P.SL_RLSE_NO
       AND C.SL_RLSE_SEQ = P.SL_RLSE_SEQ
     GROUP BY P.ITM_CD
     ORDER BY P.ITM_CD;

    /* 공정추적 검증 */
    SELECT
          C.LOT_DIV_NO
        , C.ITM_CD
        , P.ROUT_CNT
        , S.STEP_CNT
        , P.ROUT_CNT - 1 AS EXPECTED_JOIN_CNT
        , J.JOIN_CNT
      FROM @CreatedWorkOrder C
      JOIN #WorkOrderPlan P
        ON P.SL_RLSE_NO = C.SL_RLSE_NO
       AND P.SL_RLSE_SEQ = C.SL_RLSE_SEQ
      OUTER APPLY
      (
          SELECT COUNT(*) AS STEP_CNT
            FROM dbo.TB_FPRF_N2ND_STEP_ROUT X
           WHERE X.CHNL_CD = @CHNL_CD
             AND X.PROD_ORD_NO = C.LOT_DIV_NO
      ) S
      OUTER APPLY
      (
          SELECT COUNT(*) AS JOIN_CNT
            FROM dbo.TB_FPRF_N2ND_JOIN_ROUT X
            JOIN dbo.TB_FPRF_N2ND_STEP_ROUT Y
              ON Y.CHNL_CD = X.CHNL_CD
             AND Y.PROC_LOT_NO = X.PROC_LOT_NO
           WHERE Y.CHNL_CD = @CHNL_CD
             AND Y.PROD_ORD_NO = C.LOT_DIV_NO
      ) J
     ORDER BY C.LOT_DIV_NO;

    IF @APPLY = 1
    BEGIN
        COMMIT;
        SELECT
              'COMMIT' AS EXECUTION_RESULT
            , '주문생산 작업지시 225건이 반영되었습니다.' AS RESULT_MESSAGE;
    END
    ELSE
    BEGIN
        ROLLBACK;
        SELECT
              'ROLLBACK' AS EXECUTION_RESULT
            , '@APPLY=0이므로 작업지시와 공정추적 데이터가 모두 롤백되었습니다.' AS RESULT_MESSAGE;
    END;
END TRY
BEGIN CATCH
    SELECT
          ERROR_NUMBER() AS ERROR_NUMBER
        , ERROR_MESSAGE() AS ERROR_MESSAGE
        , ERROR_PROCEDURE() AS ERROR_PROCEDURE
        , ERROR_LINE() AS ERROR_LINE;

    IF CURSOR_STATUS('local', 'work_order_cursor') >= 0
        CLOSE work_order_cursor;

    IF CURSOR_STATUS('local', 'work_order_cursor') > -3
        DEALLOCATE work_order_cursor;

    IF @@TRANCOUNT > 0
        ROLLBACK;

    THROW;
END CATCH;
