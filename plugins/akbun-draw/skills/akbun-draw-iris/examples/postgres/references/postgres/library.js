const blog = (id, title, point) => [
  'Egor Rogov · Postgres Professional',
  title,
  point,
  'https://postgrespro.com/blog/pgsql/' + id,
]
const book = (page, title, point) => [
  'Hironobu Suzuki · InterDB',
  title,
  point,
  'https://www.interdb.jp/pg/pgsql' + page + '.html',
]
const pg = (page, title, point) => [
  'PostgreSQL 17',
  title,
  point,
  'https://www.postgresql.org/docs/17/' + page + '.html',
]

export const shelf = {
  journey: blog(
    5969262,
    'Query execution stages',
    '클라이언트가 보낸 문자열을 바로 실행할 수는 없다. 트리를 만들고 접근 경로를 정해야 실행기가 행을 가져올 수 있다.'
  ),
  stats: blog(
    5969296,
    'Statistics',
    '플래너는 테이블의 크기와 값의 분포를 토대로 몇 행이 남을지 추정한다. 예측이 빗나가면 선택할 경로도 달라진다.'
  ),
  seq: blog(
    5969403,
    'Sequential scan',
    '한 페이지에 여섯 건이 모두 있으면 처음부터 읽는 편이 쌀 수 있다. 조건을 붙여도 읽는 페이지 수가 같을 수 있는 이유다.'
  ),
  nested: blog(
    5969618,
    'Nested loop',
    '바깥쪽 행 하나마다 안쪽에서 짝을 찾는 방법도 있다. 조인 키에 인덱스가 있거나 바깥 입력이 작으면 유리할 수 있다.'
  ),
  hash: blog(
    5969673,
    'Hashing',
    '먼저 한쪽 키로 해시 표를 만든다. 다른 쪽의 각 키로 후보를 찾고 값이 같은지 비교한다. 충돌이 나도 키가 다른 행은 합치지 않는다.'
  ),
  merge: blog(
    5969770,
    'Sort and merge',
    '양쪽이 같은 키 순서로 들어온다면 앞에서부터 대조할 수 있다. 해시 표가 모든 조인의 필수 단계는 아니다.'
  ),
  log: blog(
    5967958,
    'Write-Ahead Log',
    '메모리에서 고친 데이터 페이지보다 복구에 필요한 로그가 먼저 영구 저장소에 도달해야 한다.'
  ),
  checkpoint: blog(
    5967965,
    'Checkpoint',
    '체크포인트는 복구를 어디서부터 다시 시작할지 정한다. 개별 주문을 커밋할 때마다 모든 데이터 파일을 동기화하지는 않는다.'
  ),
  rows: blog(
    5967892,
    'Row Versions',
    '같은 논리 행의 여러 버전이 공존할 수 있다. 행 주소를 찾은 뒤에도 현재 스냅샷에 보이는 버전인지 확인한다.'
  ),
  pages: book(
    '01/03',
    'Heap Table Structure',
    '행을 찾는 물리 주소는 페이지 번호와 그 안의 항목 번호다. 여기서는 (11, 7)이 11번 페이지의 7번 항목을 뜻한다.'
  ),
  stages: book(
    '03/01',
    'Query Processing · Overview',
    '파싱은 문법을 검사한다. 존재하지 않는 테이블이나 열 이름은 분석 단계에서야 걸러질 수 있다.'
  ),
  buffer: book(
    '08/02',
    'Buffer Manager Structure',
    '공유 버퍼에는 테이블과 인덱스의 페이지가 들어간다. 버퍼 표가 필요한 페이지와 메모리 슬롯을 연결한다.'
  ),
  read: book(
    '08/04',
    'Buffer Management Mechanisms',
    '버퍼에 페이지가 있으면 그 자리를 사용한다. 없으면 슬롯을 확보하고 파일에서 읽는다. 운영체제 캐시가 이 읽기를 처리할 수도 있다.'
  ),
  write: book(
    '09/01',
    'Write-Ahead Logging · Overview',
    '메모리에 새 행을 쓴 페이지는 변경된 상태가 된다. 데이터 파일에 나중에 쓰더라도 WAL이 있으면 복구할 수 있다.'
  ),
  estimate: [
    'pganalyze',
    'The Basics of Postgres Query Planning',
    'SQL은 어떤 값을 원하는지 말한다. EXPLAIN은 선택한 방법과 추정치를, ANALYZE를 붙이면 실제 실행 결과의 통계도 보여 준다.',
    'https://pganalyze.com/docs/explain/basics-of-postgres-query-planning',
  ],
  path: pg('query-path', 'The Path of a Query', '파싱·재작성·계획·실행의 순서와 각 단계가 전달하는 자료 구조.'),
  parser: pg('parser-stage', 'The Parser Stage', '토큰과 구문 트리, 이름과 자료형을 해석한 쿼리 트리의 차이.'),
  rewrite: pg(
    'rule-system',
    'The PostgreSQL Rule System',
    '재작성 전후의 표현은 모두 쿼리 트리다. 이 실험의 기본 테이블에는 적용할 사용자 규칙이 없다.'
  ),
  planner: pg('planner-optimizer', 'Planner / Optimizer', '인덱스가 존재해도 비용을 고려해 순차 탐색을 택할 수 있다.'),
  executor: pg(
    'executor',
    'Executor',
    '상위 노드가 행을 요청하고 하위 노드가 행이나 종료 신호를 돌려준다. 일부 노드는 결과를 내기 전 입력을 모은다.'
  ),
  explain: pg('using-explain', 'Using EXPLAIN', '실행 계획에서 필터, 조인, InitPlan과 실제 행 수를 읽는 법.'),
  blocks: pg(
    'sql-explain',
    'EXPLAIN · BUFFERS',
    '상위 노드의 버퍼 횟수에는 하위 노드가 포함된다. 이 예시의 수치는 실행부 기준이며 계획 단계는 제외한다.'
  ),
  tree: pg('btree', 'B-Tree Indexes', '내부 페이지는 자식 페이지를, 리프의 항목은 테이블 행을 가리킨다.'),
  inspect: pg('pageinspect', 'pageinspect', 'bt_metap과 bt_page_items로 예제의 루트와 리프 항목을 대조했다.'),
  protocol: pg(
    'protocol-flow',
    'Message Flow · Simple Query',
    '한 메시지 안의 두 문장은 구문을 먼저 확인한다. 문장별 완료 응답과 전체 처리 종료 신호는 구별된다.'
  ),
  insert: pg('sql-insert', 'INSERT', 'RETURNING을 생략한 예제에서는 데이터 행 대신 완료 태그로 삽입 건수를 알린다.'),
  wal: pg(
    'wal-intro',
    'Write-Ahead Logging',
    '커밋 시점에 해당 WAL을 먼저 저장하면 변경한 데이터 페이지는 나중에 기록할 수 있다.'
  ),
  sync: pg(
    'wal-async-commit',
    'Asynchronous Commit',
    '여기서는 동기 커밋을 사용한다. 비동기 커밋에서는 성공 응답과 WAL 저장의 순서가 달라질 수 있다.'
  ),
  waldump: pg(
    'pgwalinspect',
    'pg_walinspect',
    '같은 트랜잭션 ID의 WAL 레코드를 로그 위치 순서로 읽어서 쓰기 단계를 대조했다.'
  ),
  set: pg(
    'queries-union',
    'Combining Queries',
    'UNION ALL은 중복 제거 없이 결과를 하나로 합친다. ORDER BY가 없으면 출력 순서를 약속하지 않는다.'
  ),
}
