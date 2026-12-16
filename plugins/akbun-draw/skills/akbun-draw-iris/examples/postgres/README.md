# PostgreSQL 17.12 쿼리 실험 재현

이 예제의 화면과 장면은 PostgreSQL 전용이다. [데이터와 출처](references/postgres/)에서 쿼리, 실측값, 각 단원의 동작과 근거를 확인할 수 있다. 실제 SQL 실행은 빌드에 필요하지 않다. [experiment.sql](references/postgres/experiment.sql)은 확장 설치, 버퍼 비우기, 체크포인트, 데이터 변경을 수행하므로 **새로 만든 일회용 PostgreSQL 17 환경에서만** 실행한다. 계획과 페이지 주소는 실행 환경에 따라 달라진다.

S는 스킬의 절대 경로, D는 빈 작업 폴더의 절대 경로다. Node.js 22.12 이상, npm, Chrome을 사용한다. 영상 출력에는 ffmpeg가 필요하다.

```sh
E="$S/examples/postgres"
mkdir -p "$D"
cp "$E/package.json" "$E/package-lock.json" "$D/"
cd "$D"
npm ci --ignore-scripts
node --test "$E/scripts/test_iris.mjs"
node "$E/scripts/build.mjs" query-lab.html
node "$E/scripts/verify.mjs" query-lab.html
node "$S/scripts/render.mjs" query-lab.html query.mp4 1080 1920
```

HTML을 열고 JOIN에서 마지막 주문의 키를 9에서 2로 바꾸면 결과가 5행에서 6행으로 바뀐다. 원본 데이터와 실행 계획은 바뀌지 않는다.
