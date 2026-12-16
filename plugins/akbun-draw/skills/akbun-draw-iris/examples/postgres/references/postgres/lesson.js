import { parts, links } from './machine.js'
import { shelf } from './library.js'
import * as scans from './scan.js'
import * as relations from './relational.js'
import * as writes from './write.js'
import sample from './measurements.json' with { type: 'json' }
import queries from './queries.json' with { type: 'json' }

const start = ['client', 'parser', 'catalog', 'planner', 'exec']
const messages = ['SQL', '구문 트리', '쿼리 트리', '실행 계획']
function shot(seconds, title, caption, route, flow, action) {
  return { seconds, title, caption, route, flow, action }
}
function response(value, title, caption) {
  return shot(3.9, title, caption, ['exec', 'client'], [value])
}
const page = (key) => queries[key].replace(' FROM', '\nFROM').replace(' WHERE', '\nWHERE').split('\n')
const actions = { ...scans, ...relations, ...writes }
const minimum = {
  label: '수량 바꾸기',
  title: '몇 개부터 통과시킬까요?',
  question: '주문 6건을 그대로 두고 WHERE의 수량 기준만 바꿔 보세요.',
  options: [1, 2, 3, 4, 5].map((n) => [n, n + '개 이상']),
  select(n) {
    const rows = sample.orders.filter((r) => r.qty >= n)
    return {
      title: '수량 ' + n + '개 이상',
      sql: page('where').map((line) => line.replace('>= 3', '>= ' + n)),
      caption: '같은 주문 6건을 검사합니다.\n몇 건이 통과할까요?',
      result:
        '통과 ' +
        rows.length +
        '건, 제외 ' +
        (6 - rows.length) +
        '건입니다.\n' +
        (rows.length ? '주문 번호  ' + rows.map((r) => r.id).join(', ') : '조건을 만족한 주문이 없습니다.'),
      operation: (draw, p) => scans.filter(draw, p, n),
    }
  },
}
const missingKey = {
  label: '키 바꾸기',
  title: '마지막 주문의 음료 키를 바꾸면?',
  question: '기본 데이터에서 주문 6번의 음료 키는 9입니다. SQL은 그대로 두고 이 키만 바꿔 보세요.',
  options: [...sample.drinks.map((d) => [d.id, d.id + ' · ' + d.name]), [9, '9 · 없음']],
  select(key) {
    const input = sample.orders.map((o) => (o.id === 6 ? { ...o, drink_id: key } : o))
    const drink = sample.drinks.find((d) => d.id === key)
    return {
      title: '6번 주문의 키는 ' + key,
      caption: '주문 6번의 음료 키가 ' + key + '이면\n결과는 몇 행이 될까요?',
      result: drink
        ? '주문 6번에 ' + drink.name + '를 연결했습니다.\n결과는 모두 6행입니다.'
        : '음료 키 9는 표에 없습니다.\n마지막 주문을 빼고 5행입니다.',
      operation: (draw, p) => relations.probe(draw, p, input),
    }
  },
}
const chapters = [
  {
    name: 'DB 열기',
    tag: '데이터베이스 내부',
    byline: 'PostgreSQL   ' + sample.environment.version,
    refs: ['journey', 'stages', 'path', 'executor'],
    plans: [],
    note: '금빛 선은 부품 사이의 요청과 응답입니다. 부품은 PostgreSQL의 논리적인 역할을 표현합니다. 앱은 서버 밖에서 요청을 보내며, 실제로 각 역할이 별도 장치나 프로세스인 것은 아닙니다.',
    quiz: ['실행기가 받는 것은 무엇일까요?', '실행 계획', 'SQL 원문', '플래너가 고른 계획을 실행기가 따라갑니다.'],
    shots: [
      {
        ...shot(8.5, '쿼리 한 줄의 여정', '데이터베이스를 열고\n쿼리와 데이터가 오가는 길을 봅니다.', [], []),
        open: true,
      },
    ],
  },
  {
    name: 'SELECT',
    tag: '01    SELECT',
    sql: page('select'),
    plans: ['select'],
    refs: ['journey', 'parser', 'rewrite', 'stats', 'planner', 'seq', 'executor'],
    note: 'orders는 주문 6개가 한 페이지에 들어갑니다. 이 계획의 Seq Scan이 가시성을 확인하고 필요한 열을 출력합니다. 행을 가져오는 일과 열을 고르는 일은 구분해서 그렸습니다. 실제로는 한 행씩 이어집니다.',
    quiz: [
      '출력에서 drink_id를 빼면 몇 행이 남을까요?',
      '6행',
      '2행',
      '출력할 열은 두 개입니다. 행을 거르는 조건은 없습니다.',
    ],
    shots: [
      shot(
        6.4,
        'SQL을 쪼개기',
        '파서가 단어와 기호를 나눠\n구문 트리를 만듭니다.',
        start.slice(0, 2),
        messages.slice(0, 1),
        'parse'
      ),
      shot(
        6.2,
        '이름에 의미 붙이기',
        '테이블과 열, 자료형을 확인하고\n적용할 규칙을 찾습니다.',
        start.slice(1, 3),
        messages.slice(1, 2),
        'resolveNames'
      ),
      shot(
        5.9,
        '읽는 방법 고르기',
        '주문 6개가 한 페이지에 있습니다.\n플래너가 순차 스캔을 고릅니다.',
        start.slice(2, 4),
        messages.slice(2, 3),
        'plan'
      ),
      shot(
        9.6,
        '한 행씩 요청하기',
        '실행기가 공유 버퍼의 페이지에서\n보이는 행을 차례로 꺼냅니다.',
        ['planner', 'exec', 'cache', 'exec'],
        ['실행 계획', '페이지 요청', '페이지 참조'],
        'pull'
      ),
      shot(4.5, '두 열만 남기기', '각 행에서 주문 번호와 수량을 골라\n앱으로 돌려줍니다.', ['exec'], [], 'project'),
      response('6행', '주문 여섯 건', '행은 6개 그대로입니다.\n열은 3개에서 2개로 줄었습니다.'),
    ],
  },
  {
    name: 'WHERE',
    tag: '02    WHERE',
    sql: page('where'),
    plans: ['where'],
    refs: ['seq', 'rows', 'stats', 'explain', 'executor'],
    note: 'qty에 인덱스가 없습니다. Seq Scan에서 수량을 비교합니다. 스캔한 여섯 행 가운데 두 행을 반환했고, 실행 계획의 Rows Removed by Filter는 4입니다.',
    quiz: ['수량이 3인 주문은 어떤 경로로 갈까요?', '통과', '제외', '>= 조건은 경계인 3을 포함합니다.'],
    shots: [
      shot(
        5.3,
        '수량이 3개 이상이면',
        'WHERE 조건도 계획에 담깁니다.\n이번에는 스캔 중에 검사합니다.',
        start,
        messages
      ),
      {
        ...shot(
          11,
          '조건을 통과한 행',
          '수량이 3 이상이면 오른쪽으로,\n작으면 아래로 빠집니다.',
          ['exec', 'cache', 'exec'],
          ['주문 요청', '페이지 참조'],
          'filter'
        ),
        exercise: minimum,
      },
      response('2행', '2번과 5번만 도착', '6행을 읽고 4행을 제외했습니다.\n남은 수량은 3개와 4개입니다.'),
    ],
  },
  {
    name: '인덱스',
    tag: '03    INDEX SCAN',
    sql: page('index'),
    plans: ['cold', 'index'],
    refs: ['estimate', 'planner', 'tree', 'inspect', 'pages', 'rows', 'buffer', 'read', 'blocks'],
    note: '4,096행에서 한 명을 찾았습니다. 순차 스캔을 유도한 비교 계획의 총비용은 74.20, 기본 계획은 8.30입니다. 비용은 밀리초 단위가 아닙니다. 테이블 11번 페이지만 버퍼에서 내리고 재조회해 읽기 횟수를 비교했습니다. 파일 읽기는 운영체제 캐시에 적중할 수도 있습니다.',
    quiz: [
      '인덱스가 찾은 (11, 7)은 무엇일까요?',
      '테이블 페이지와 항목 번호',
      '행 수와 열 수',
      '이 인덱스는 이름을 담고 있지 않아 테이블에서 행을 읽습니다.',
    ],
    shots: [
      shot(
        7.5,
        '4,096명 중 한 명',
        '예상 비용을 비교해 기본 키\n인덱스를 쓰는 경로를 고릅니다.',
        start.slice(0, 4),
        messages.slice(0, 3),
        'compare'
      ),
      shot(
        7.4,
        '키에서 주소로',
        '루트에서 리프 7로 내려갑니다.\n2042의 행 주소는 (11, 7)입니다.',
        ['planner', 'exec', 'tree'],
        ['Index Scan', '키 2042'],
        'descend'
      ),
      shot(
        7.4,
        '페이지가 없을 때',
        '공유 버퍼에 11번이 없습니다.\n파일에서 한 페이지를 읽어 옵니다.',
        ['tree', 'cache', 'file', 'cache'],
        ['(11, 7)', '11번 읽기', '8 KiB'],
        'pageIn'
      ),
      shot(
        6.25,
        '보이는 행 확인하기',
        '11번 페이지의 7번 항목을 찾아\n현재 보이는 행인지 검사합니다.',
        ['cache', 'exec'],
        ['페이지 11'],
        'fetchRow'
      ),
      response('지우', '찾은 이름은 지우', '인덱스 두 페이지는 메모리에 있었고\n테이블 한 페이지만 읽었습니다.'),
      shot(
        9.6,
        '다시 찾으면',
        '이번에는 세 페이지 모두 적중해\n파일을 읽지 않았습니다.',
        [...start, 'tree', 'cache'],
        [...messages, '키 2042', '페이지 요청'],
        'reuse'
      ),
      shot(
        3.8,
        '같은 답, 다른 비용',
        '첫 조회는 파일 읽기 1회,\n두 번째는 0회입니다.',
        ['cache', 'exec', 'client'],
        ['버퍼 적중', '지우']
      ),
    ],
  },
  {
    name: 'JOIN',
    tag: '04    INNER JOIN',
    sql: ['SELECT o.id, d.name', 'FROM orders o JOIN drinks d', 'ON o.drink_id = d.id;'],
    plans: ['join'],
    refs: ['hash', 'nested', 'merge', 'planner', 'explain'],
    note: '작은 drinks 쪽이 해시 표를 만듭니다. 실제 계획은 1,024버킷에 1배치이며 화면에는 저장한 키만 그렸습니다. 주문의 키로 후보를 찾은 뒤 동등 조건을 확인합니다. 이 예제에는 외래 키 제약이 없어 짝이 없는 키 9가 있습니다. 다른 데이터에서는 다른 조인 방식도 가능합니다.',
    quiz: [
      '음료 키가 9인 주문 6번은 어디로 갈까요?',
      '결과에서 제외',
      '이름 없이 반환',
      'INNER JOIN은 일치하는 키가 있는 행만 합칩니다.',
    ],
    shots: [
      shot(5, '두 표를 연결하기', '주문에는 음료 번호가 있고\n음료 표에는 이름이 있습니다.', start, messages),
      shot(
        8.2,
        '먼저 해시 표 만들기',
        '작은 음료 표를 읽어\n키로 이름을 찾을 수 있게 합니다.',
        ['exec', 'cache', 'exec'],
        ['drinks', '페이지 참조'],
        'buildHash'
      ),
      {
        ...shot(
          12.7,
          '주문마다 짝 찾기',
          '음료 키가 같으면 이름을 붙입니다.\n9번 음료는 표에 없습니다.',
          ['exec', 'cache', 'exec'],
          ['orders', '페이지 참조'],
          'probe'
        ),
        exercise: missingKey,
      },
      response('5행', '6건 중 5건 연결', '주문 1번과 3번은 같은 라테입니다.\n6번은 짝이 없어 빠졌습니다.'),
    ],
  },
  {
    name: '다중 SELECT',
    tag: '05    SIMPLE QUERY',
    sql: ['SELECT name FROM drinks', 'WHERE id = 2;', 'SELECT sum(qty) FROM orders', 'WHERE drink_id = 2;'],
    plans: ['multi1', 'multi2'],
    refs: ['protocol', 'parser', 'executor'],
    note: '하나의 Simple Query 메시지에 세미콜론으로 구분한 SELECT 두 개를 넣었습니다. 전체 구문을 먼저 검사한 뒤 문장별로 분석·계획·실행합니다. 각 문장에 결과와 완료 태그가 따로 오고 메시지 끝에서 ReadyForQuery가 한 번 옵니다.',
    quiz: [
      '하나의 메시지에서 두 SELECT를 실행하면?',
      '결과 집합 두 개',
      '합쳐진 결과 한 개',
      '한 요청에 여러 문장을 보냈습니다. UNION ALL은 한 문장 안에서 두 결과를 합칩니다.',
    ],
    shots: [
      shot(
        6.9,
        '한 요청에 두 문장',
        '세미콜론으로 문장을 나눕니다.\n먼저 둘 다 문법을 검사합니다.',
        ['client', 'parser'],
        ['SQL 두 문장'],
        'split'
      ),
      {
        ...shot(
          8.4,
          '첫 번째 결과',
          '첫 문장을 계획하고 실행해\n2번 음료의 이름을 찾습니다.',
          start.slice(1),
          messages.slice(1),
          'firstLookup'
        ),
        sql: page('multi1'),
      },
      {
        ...response(
          '라테 · 완료',
          '첫 문장 완료',
          '앱이 첫 결과인 라테를 받습니다.\n다음 문장은 이미 서버에 있습니다.'
        ),
        sql: page('multi1'),
      },
      {
        ...shot(
          9.8,
          '두 번째 결과',
          '두 번째 문장을 따로 계획해\n주문 수량 1과 2를 더합니다.',
          start.slice(1),
          messages.slice(1),
          'sum'
        ),
        sql: page('multi2'),
      },
      shot(
        6.4,
        '결과도 따로 두 개',
        '문장마다 결과를 돌려주고\n마지막에 다음 요청을 받습니다.',
        ['exec', 'client'],
        ['3 · 완료'],
        'twoResults'
      ),
    ],
  },
  {
    name: '서브쿼리',
    tag: '06    INITPLAN',
    sql: ['SELECT name FROM drinks', 'WHERE id = (SELECT drink_id', 'FROM orders WHERE id = 4);'],
    plans: ['sub'],
    refs: ['explain', 'executor', 'planner'],
    note: '바깥 행에 의존하지 않는 스칼라 서브쿼리입니다. 이 계획에서 InitPlan 1은 한 번 실행되고 값 3을 바깥 필터에 공급합니다. 모든 서브쿼리가 한 번만 실행되는 것은 아닙니다.',
    quiz: [
      '이 예제에서 안쪽 SELECT가 값을 주는 곳은?',
      '바깥 SELECT의 필터',
      '앱의 첫 결과 창',
      '문장 하나가 값 3을 중간에 사용해 모카를 반환합니다.',
    ],
    shots: [
      shot(
        9.1,
        '안쪽에서 키 구하기',
        '주문 4번의 음료 키를 한 번 구해\n바깥 조건에 넘깁니다.',
        start,
        messages,
        'innerQuery'
      ),
      shot(
        6.6,
        '값을 조건에 넣기',
        '음료 표에서 id가 3인 행을 찾아\n이름을 꺼냅니다.',
        ['exec', 'cache', 'exec'],
        ['drinks', '페이지 참조'],
        'outerQuery'
      ),
      response('모카', '앱에는 한 번만', '중간 값 3은 실행기 안에서 쓰고\n최종 결과 모카만 보냅니다.'),
    ],
  },
  {
    name: 'UNION ALL',
    tag: '07    UNION ALL',
    sql: ['SELECT id FROM orders', 'WHERE qty >= 3 UNION ALL', 'SELECT id FROM orders', 'WHERE drink_id = 2;'],
    plans: ['union'],
    refs: ['set', 'executor', 'explain'],
    note: '두 갈래가 같은 형식의 열을 만듭니다. 이 계획의 Append는 첫 스캔의 결과와 두 번째 스캔의 결과를 이어 냅니다. UNION ALL은 중복을 제거하지 않습니다. ORDER BY가 없어 출력 순서를 보장하지 않습니다.',
    quiz: [
      '두 갈래에 같은 주문 번호가 나오면?',
      '두 번 남음',
      '한 번만 남음',
      'UNION ALL은 두 입력을 그대로 이어 붙입니다.',
    ],
    shots: [
      shot(5.1, '두 갈래의 스캔', '수량 조건과 음료 조건을\n각각 다른 스캔에서 검사합니다.', start, messages),
      shot(
        9.1,
        '행을 이어 붙이기',
        '두 스캔이 고른 2행씩을 Append가\n한 결과 집합으로 잇습니다.',
        ['exec', 'cache', 'exec'],
        ['orders', '페이지 참조'],
        'append'
      ),
      response('4행', '한 열에 네 행', '2번과 5번, 1번과 3번을 받습니다.\n중복이 있어도 그대로 남깁니다.'),
    ],
  },
  {
    name: 'INSERT',
    tag: '08    INSERT',
    sql: ['INSERT INTO orders', '  (id, drink_id, qty)', 'VALUES (7, 2, 3);'],
    plans: ['insert'],
    refs: ['insert', 'write', 'log', 'waldump', 'wal', 'sync', 'checkpoint'],
    note: 'BEGIN으로 시작한 트랜잭션입니다. 삽입문은 테이블과 기본 키 인덱스를 바꿔 WAL 레코드 두 개를 남겼습니다. 별도 COMMIT 레코드까지 거래 ID로 확인했습니다. 동기 커밋이므로 해당 WAL을 저장한 뒤 커밋 성공을 알립니다. 데이터 페이지를 파일에 쓰는 시점은 별개입니다.',
    quiz: [
      '동기 커밋의 성공 응답 전에 필요한 일은?',
      '커밋 WAL까지 저장',
      '모든 데이터 페이지 저장',
      'WAL을 사용하면 변경된 데이터 페이지를 뒤에 기록할 수 있습니다.',
    ],
    shots: [
      shot(9.1, '새 주문 만들기', '7번 주문에 음료 2번과 수량 3을\n넣어 한 행을 만듭니다.', start, messages, 'values'),
      shot(
        6.2,
        '빈자리에 행 쓰기',
        '실행기가 버퍼의 페이지를 바꾸고\n복구용 로그를 만듭니다.',
        ['exec', 'cache'],
        ['새 주문'],
        'insertRow'
      ),
      shot(
        6.8,
        '기본 키도 갱신',
        '키 7과 행 주소를 인덱스에 넣고\n이 변경도 로그에 남깁니다.',
        ['cache', 'exec', 'tree'],
        ['페이지 0', '7 → (0, 7)'],
        'indexRow'
      ),
      shot(
        4.1,
        '한 행 삽입 완료',
        '삽입문을 마쳤습니다.\n이제 앱이 커밋을 요청합니다.',
        ['tree', 'exec', 'client'],
        ['인덱스 반영', 'INSERT 0 1']
      ),
      {
        ...shot(
          8.5,
          '로그부터 저장하기',
          '동기 커밋은 커밋 기록까지\nWAL 파일에 저장되길 기다립니다.',
          ['client', 'parser', 'catalog', 'txn', 'wal'],
          ['COMMIT', '구문 트리', '거래 제어', '로그 저장'],
          'flush'
        ),
        sql: ['COMMIT;'],
      },
      {
        ...shot(
          7.8,
          '이제 커밋 성공',
          '앱이 성공 응답을 받습니다.\n데이터 페이지는 나중에 써도 됩니다.',
          ['wal', 'txn', 'client'],
          ['저장 완료', 'COMMIT'],
          'commit'
        ),
        sql: ['COMMIT;'],
      },
    ],
  },
]

export default {
  title: '쿼리 해부실',
  subtitle: 'PostgreSQL ' + sample.environment.version,
  emblem: 'database',
  parts,
  links,
  actions,
  chapters,
  shelf,
  context:
    'PostgreSQL 17.12 실측값을 바탕으로 만든 시뮬레이션입니다. 시간과 부품 배치는 설명용입니다. 각 조회는 삽입 전 데이터에서 시작하며, ORDER BY가 없어 행 순서는 달라질 수 있습니다.',
  labels: {
    cold: '테이블 페이지를 내린 뒤',
    index: '같은 키 재조회',
    multi1: '첫 번째 문장',
    multi2: '두 번째 문장',
    insert: '삽입문 실행 계획',
  },
  tables: { orders: sample.orders, drinks: sample.drinks },
  queries,
  results: sample.results,
  plans: sample.plans,
}
