# akbun-aitools

akbun(악분)이 매일 쓰는 AI skill을 Claude Code, Codex, Antigravity plugin으로 묶었습니다.

- [설치](#설치)
- [재설치](#재설치)
- [plugin](#plugin)
- [mod](#mod)
- [plugin 예시](#plugin-예시)
- [plugin 목록](#plugin-목록)

## 설치

Claude Code와 Codex 명령의 `akbun-draw`를 설치할 plugin 이름으로 바꿔 실행합니다. plugin 이름은 아래 표에 있습니다.

터미널 명령은 각 블록의 변수로 profile 디렉터리를 정합니다. 기본값은 기본 profile 위치(`~/.claude`, `~/.codex`, Antigravity는 `~` 아래 `.gemini`)입니다. 다른 profile을 쓰면 실행 전에 `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `AGY_HOME`을 그 디렉터리의 절대 경로로 지정합니다. Claude Code 입력창 명령은 그 Claude Code가 쓰는 profile에 설치됩니다.

Claude Code 입력창에서 marketplace를 등록하고 plugin을 설치하는 명령입니다.

```bash
/plugin marketplace add choisungwook/akbun-aitools
/plugin install akbun-draw@akbun-aitools
/reload-plugins
```

Codex에서 marketplace를 등록하고 plugin을 설치하는 명령입니다.

```bash
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
CODEX_HOME="$CODEX_DIR" codex plugin marketplace add choisungwook/akbun-aitools --json
CODEX_HOME="$CODEX_DIR" codex plugin add akbun-draw@akbun-aitools --json
```

Antigravity는 Google 공식 marketplace만 등록할 수 있어서 저장소를 받은 뒤 plugin 폴더를 지정해 설치합니다. 아래 명령은 이 저장소의 모든 plugin을 한 번에 설치합니다. Antigravity는 profile 전용 변수가 없고 `HOME` 아래 `.gemini/config`를 쓰므로 `AGY_HOME`을 `HOME`으로 넘깁니다. 설치하면 `$AGY_HOME/.gemini/config/plugins/`로 복사되므로 받은 폴더는 지워도 됩니다. 새 agent 세션부터 skill이 보입니다.

```bash
rm -rf /tmp/akbun-aitools
git clone --depth 1 https://github.com/choisungwook/akbun-aitools /tmp/akbun-aitools
AGY_HOME="${AGY_HOME:-$HOME}"
for d in /tmp/akbun-aitools/plugins/*/; do HOME="$AGY_HOME" agy plugin install "${d%/}"; done
```

## 재설치

plugin을 최신 버전으로 다시 받을 때 씁니다. 외부 marketplace는 자동으로 갱신되지 않습니다.

<details>
<summary>Claude Code 깨끗하게 재설치</summary>

Claude Code의 marketplace를 갱신한 뒤 marketplace에 있는 모든 plugin을 지우고 다시 설치하는 터미널 명령입니다. `jq`가 필요합니다. 끝나면 Claude Code에서 `/reload-plugins`를 실행합니다.

```bash
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin marketplace update akbun-aitools
for P in $(jq -r '.plugins[].name' "$CLAUDE_DIR"/plugins/marketplaces/akbun-aitools/.claude-plugin/marketplace.json); do
  CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin uninstall $P@akbun-aitools
  CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin install $P@akbun-aitools
done
```

</details>

<details>
<summary>Codex 깨끗하게 재설치</summary>

Codex의 캐시를 비우고 marketplace를 다시 받은 뒤 모든 plugin을 지우고 다시 설치하는 터미널 명령입니다. `jq`가 필요합니다.

```bash
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
rm -rf "$CODEX_DIR"/plugins/cache/akbun-aitools "$CODEX_DIR"/.tmp/marketplaces/akbun-aitools
CODEX_HOME="$CODEX_DIR" codex plugin marketplace add choisungwook/akbun-aitools --json
for P in $(jq -r '.plugins[].name' "$CODEX_DIR"/.tmp/marketplaces/akbun-aitools/.agents/plugins/marketplace.json); do
  CODEX_HOME="$CODEX_DIR" codex plugin remove $P@akbun-aitools --json
  CODEX_HOME="$CODEX_DIR" codex plugin add $P@akbun-aitools --json
done
CODEX_HOME="$CODEX_DIR" codex plugin list --json
```

</details>

<details>
<summary>Antigravity 깨끗하게 재설치</summary>

Antigravity의 모든 plugin을 지우고 남은 복사본까지 비운 뒤 저장소를 새로 받아 다시 설치하는 터미널 명령입니다. 끝나면 agent 세션을 새로 엽니다.

```bash
rm -rf /tmp/akbun-aitools
git clone --depth 1 https://github.com/choisungwook/akbun-aitools /tmp/akbun-aitools
AGY_HOME="${AGY_HOME:-$HOME}"
for d in /tmp/akbun-aitools/plugins/*/; do
  P=$(basename "$d")
  HOME="$AGY_HOME" agy plugin uninstall "$P"
  rm -rf "$AGY_HOME"/.gemini/config/plugins/"$P"
  HOME="$AGY_HOME" agy plugin install "${d%/}"
done
HOME="$AGY_HOME" agy plugin list --json
```

</details>

## plugin

| plugin | 하는 일 |
|---|---|
| [akbun-writing](#akbun-writing) | 기술 글 쓰기, 문서 교정 |
| [akbun-draw](#akbun-draw) | 그림 프롬프트, 모션그래픽 영상, 만화 |
| [akbun-draw-architecture](#akbun-draw-architecture) | AWS·시스템 구조 다이어그램 |
| [akbun-presentation](#akbun-presentation) | 발표 덱과 대본 |
| [akbun-learning](#akbun-learning) | 개념 학습, 영상 대본, 발음, Anki |
| [akbun-analysis](#akbun-analysis) | 코드 변경 조사와 리뷰 |
| [akbun-agent-ops](#akbun-agent-ops) | agent 기억과 세션 맥락 |
| [akbun-pulse](#akbun-pulse) | GitHub·Readwise 하루·기간 요약 |
| [akbun-editvideo](#akbun-editvideo) | DaVinci Resolve 영상 편집 |
| [akbun-youtube](#akbun-youtube) | 채널·영상 설정과 분석, 스토리보드 |
| [akbun-contentcreator](#akbun-contentcreator) | 악분일상 영상 주제·대본·업로드 준비물(제목·블로그·쇼츠) |
| [akbun-thinking](#akbun-thinking) | 생각할 때 지킬 원칙 모음 |

## mod

Claude Code 화면에 정보를 더하는 hooks module입니다. Claude Code에서만 동작하고, Codex·Antigravity 설치 대상이 아닙니다.

| mod | 하는 일 |
|---|---|
| [akbun-session-meter](mods/akbun-session-meter/README.md) | 세션 ID, 예상 비용, 토큰, 컨텍스트 사용률, 에이전트 목록, 변경 파일 diff 표시 |
| [akbun-message-queue](mods/akbun-message-queue/README.md) | Claude가 일하는 동안 보낸 메시지를 입력창 위 대기열에 두고 Send now·Edit·Cancel 버튼으로 다룸 |
| [akbun-session-list](mods/akbun-session-list/README.md) | 세션 목록을 pane에 표시하고 오른쪽 클릭 메뉴로 열기·이름 변경·삭제, herdr·tmux에서 패널 나누기·분리 |

### mod 설치

두 방법 중 하나를 고릅니다. 아래 명령은 `akbun-session-meter` 기준이고, 다른 mod는 이름만 바꿉니다.

| 방법 | 설치 위치 | 이럴 때 |
|---|---|---|
| marketplace 설치 | `~/.claude/plugins/` | Claude Code가 mod를 관리하게 할 때 |
| 디렉터리 지정 | 내가 받은 폴더 | `~/.claude`에 설치하지 않고 폴더를 직접 관리할 때 |

Claude Code 입력창에서 marketplace를 등록하고 mod를 설치하는 명령입니다.

```bash
/plugin marketplace add choisungwook/akbun-aitools
/plugin install akbun-session-meter@akbun-aitools
/reload-plugins
```

터미널에서 설치하는 명령입니다. 설치 뒤 Claude Code를 다시 시작합니다.

```bash
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin marketplace add choisungwook/akbun-aitools
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin install akbun-session-meter@akbun-aitools
```

디렉터리 지정은 저장소를 받은 뒤 실행할 때 mod 폴더를 넘깁니다. 아래 예시는 `~/tools`에 받습니다.

```bash
git clone --depth 1 https://github.com/choisungwook/akbun-aitools ~/tools/akbun-aitools
claude --plugin-dir ~/tools/akbun-aitools/mods/akbun-session-meter
```

매번 지정하지 않으려면 셸 설정 파일(`~/.zshrc`, `~/.bashrc`)에 환경 변수를 넣습니다. 셸 설정 파일의 변수는 터미널에서 실행한 Claude Code만 읽습니다.

```bash
export CLAUDE_CODE_PLUGIN_DIRS="$HOME/tools/akbun-aitools/mods/akbun-session-meter"
```

데스크톱 앱은 `~/.claude/settings.json`의 `env`에 넣습니다. JSON에서는 `$HOME`이 풀리지 않으니 `~`나 절대 경로를 씁니다.

```json
{
  "env": {
    "CLAUDE_CODE_PLUGIN_DIRS": "~/tools/akbun-aitools/mods/akbun-session-meter"
  }
}
```

### mod 업데이트

marketplace로 설치했다면 최신 버전으로 다시 받는 터미널 명령입니다. 끝나면 Claude Code에서 `/reload-plugins`를 실행합니다.

```bash
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin marketplace update akbun-aitools
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin update akbun-session-meter@akbun-aitools
```

디렉터리를 지정했다면 받은 폴더를 갱신하고 Claude Code를 다시 시작합니다.

```bash
git -C ~/tools/akbun-aitools pull
```

### mod 설치 해제

Claude Code 입력창에서 mod를 지우는 명령입니다.

```bash
/plugin uninstall akbun-session-meter@akbun-aitools
/reload-plugins
```

터미널에서 지우는 명령입니다. 끝나면 Claude Code를 다시 시작합니다.

```bash
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CLAUDE_CONFIG_DIR="$CLAUDE_DIR" claude plugin uninstall akbun-session-meter@akbun-aitools
```

디렉터리를 지정했다면 `--plugin-dir` 옵션을 빼고 실행합니다. 환경 변수를 넣었다면 셸 설정 파일이나 `settings.json`에서 `CLAUDE_CODE_PLUGIN_DIRS`를 지운 뒤 Claude Code를 새로 엽니다. 표시하는 값과 사용법은 [mod README](mods/akbun-session-meter/README.md)에 있습니다.

## plugin 예시

그림을 누르면 그 skill 문서로 이동합니다.

### akbun-draw 예시

<a href="./plugins/akbun-draw/skills/akbun-draw-motion-doodle/SKILL.md"><img src="./imgs/akbun-draw-motion-doodle.png" width="33.33%" align="top" alt="akbun-draw-motion-doodle"></a><a href="./plugins/akbun-draw/skills/akbun-draw-code-window-lilac/SKILL.md"><img src="./imgs/akbun-draw-code-window-lilac.jpg" width="33.33%" align="top" alt="akbun-draw-code-window-lilac"></a><a href="./plugins/akbun-draw/skills/akbun-draw-code-nari/SKILL.md"><img src="./imgs/akbun-draw-code-nari.jpg" width="33.33%" align="top" alt="akbun-draw-code-nari"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-motion-doodle/SKILL.md"><code>akbun-draw-motion-doodle</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-code-window-lilac/SKILL.md"><code>akbun-draw-code-window-lilac</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-code-nari/SKILL.md"><code>akbun-draw-code-nari</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-raon/SKILL.md"><img src="./imgs/akbun-draw-raon.jpg" width="33.33%" align="top" alt="akbun-draw-raon"></a><a href="./plugins/akbun-draw/skills/akbun-mascot-whale/SKILL.md"><img src="./imgs/akbun-mascot-whale.png" width="33.33%" align="top" alt="akbun-mascot-whale"></a><a href="./plugins/akbun-draw/skills/akbun-draw-explain-sora/SKILL.md"><img src="./imgs/akbun-draw-explain-sora.jpg" width="33.33%" align="top" alt="akbun-draw-explain-sora"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-raon/SKILL.md"><code>akbun-draw-raon</code></a> · <a href="./plugins/akbun-draw/skills/akbun-mascot-whale/SKILL.md"><code>akbun-mascot-whale</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-explain-sora/SKILL.md"><code>akbun-draw-explain-sora</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-animation-dami/SKILL.md"><img src="./imgs/akbun-draw-animation-dami.jpg" width="33.33%" align="top" alt="akbun-draw-animation-dami"></a><a href="./plugins/akbun-draw/skills/akbun-draw-thumbnail-retro/SKILL.md"><img src="./imgs/akbun-draw-thumbnail-retro.jpg" width="33.33%" align="top" alt="akbun-draw-thumbnail-retro"></a><a href="./plugins/akbun-draw/skills/akbun-draw-thumbnail-doodle/SKILL.md"><img src="./imgs/akbun-draw-thumbnail-doodle.jpg" width="33.33%" align="top" alt="akbun-draw-thumbnail-doodle"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-animation-dami/SKILL.md"><code>akbun-draw-animation-dami</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-thumbnail-retro/SKILL.md"><code>akbun-draw-thumbnail-retro</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-thumbnail-doodle/SKILL.md"><code>akbun-draw-thumbnail-doodle</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-chalkboard/SKILL.md"><img src="./imgs/akbun-draw-chalkboard.png" width="33.33%" align="top" alt="akbun-draw-chalkboard"></a><a href="./plugins/akbun-draw/skills/akbun-draw-bori/SKILL.md"><img src="./imgs/akbun-draw-bori.jpg" width="33.33%" align="top" alt="akbun-draw-bori"></a><a href="./plugins/akbun-draw/skills/akbun-draw-moss/SKILL.md"><img src="./imgs/akbun-draw-moss/toaster-morning.jpg" width="33.33%" align="top" alt="akbun-draw-moss toaster-morning"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-chalkboard/SKILL.md"><code>akbun-draw-chalkboard</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-bori/SKILL.md"><code>akbun-draw-bori</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-moss/SKILL.md"><code>akbun-draw-moss</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-moss/SKILL.md"><img src="./imgs/akbun-draw-moss/dumpling-carry.jpg" width="33.33%" align="top" alt="akbun-draw-moss dumpling-carry"></a><a href="./plugins/akbun-draw/skills/akbun-draw-moss/SKILL.md"><img src="./imgs/akbun-draw-moss/rain-umbrella.jpg" width="33.33%" align="top" alt="akbun-draw-moss rain-umbrella"></a><a href="./plugins/akbun-draw/skills/akbun-draw-learning-mono/SKILL.md"><img src="./imgs/akbun-draw-learning-mono.jpg" width="33.33%" align="top" alt="akbun-draw-learning-mono"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-moss/SKILL.md"><code>akbun-draw-moss</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-learning-mono/SKILL.md"><code>akbun-draw-learning-mono</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-diagram-haru/SKILL.md"><img src="./imgs/akbun-draw-diagram-haru.jpg" width="33.33%" align="top" alt="akbun-draw-diagram-haru"></a><a href="./plugins/akbun-draw/skills/akbun-draw-diagram-haru/SKILL.md"><img src="./imgs/akbun-draw-diagram-haru-stack.jpg" width="33.33%" align="top" alt="akbun-draw-diagram-haru stack 레이아웃"></a><a href="./plugins/akbun-draw/skills/akbun-draw-wash/SKILL.md"><img src="./imgs/akbun-draw-wash.jpg" width="33.33%" align="top" alt="akbun-draw-wash"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-diagram-haru/SKILL.md"><code>akbun-draw-diagram-haru</code></a> (위·아래 비교: 요청에 <code>stack 배치</code>) · <a href="./plugins/akbun-draw/skills/akbun-draw-wash/SKILL.md"><code>akbun-draw-wash</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-template-comedy/SKILL.md"><img src="./imgs/akbun-draw-template-comedy.jpg" width="33.33%" align="top" alt="akbun-draw-template-comedy"></a><a href="./plugins/akbun-draw/skills/akbun-draw-template-cartoon/SKILL.md"><img src="./imgs/akbun-draw-template-cartoon.jpg" width="33.33%" align="top" alt="akbun-draw-template-cartoon"></a><a href="./plugins/akbun-draw/skills/akbun-draw-sena/SKILL.md"><img src="./imgs/akbun-draw-sena.jpg" width="33.33%" align="top" alt="akbun-draw-sena"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-template-comedy/SKILL.md"><code>akbun-draw-template-comedy</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-template-cartoon/SKILL.md"><code>akbun-draw-template-cartoon</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-sena/SKILL.md"><code>akbun-draw-sena</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-juno/SKILL.md"><img src="./imgs/akbun-draw-juno.jpg" width="33.33%" align="top" alt="akbun-draw-juno"></a><a href="./plugins/akbun-draw/skills/akbun-draw-storybook-vintage/SKILL.md"><img src="./imgs/akbun-draw-storybook-vintage.jpg" width="33.33%" align="top" alt="akbun-draw-storybook-vintage"></a><a href="./plugins/akbun-draw/skills/akbun-draw-title-nib/SKILL.md"><img src="./imgs/akbun-draw-title-nib.jpg" width="33.33%" align="top" alt="akbun-draw-title-nib"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-juno/SKILL.md"><code>akbun-draw-juno</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-storybook-vintage/SKILL.md"><code>akbun-draw-storybook-vintage</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-title-nib/SKILL.md"><code>akbun-draw-title-nib</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-gaon/SKILL.md"><img src="./imgs/akbun-draw-gaon.jpg" width="33.33%" align="top" alt="akbun-draw-gaon"></a><a href="./plugins/akbun-draw/skills/akbun-draw-title-pastel/SKILL.md"><img src="./imgs/akbun-draw-title-pastel.jpg" width="33.33%" align="top" alt="akbun-draw-title-pastel"></a><a href="./plugins/akbun-draw/skills/akbun-draw-character-hana/SKILL.md"><img src="./imgs/akbun-draw-character-hana.png" width="33.33%" align="top" alt="akbun-draw-character-hana"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-gaon/SKILL.md"><code>akbun-draw-gaon</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-title-pastel/SKILL.md"><code>akbun-draw-title-pastel</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-character-hana/SKILL.md"><code>akbun-draw-character-hana</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-character-byeol/SKILL.md"><img src="./imgs/akbun-draw-character-byeol/mira.png" width="33.33%" align="top" alt="akbun-draw-character-byeol mira"></a><a href="./plugins/akbun-draw/skills/akbun-draw-character-byeol/SKILL.md"><img src="./imgs/akbun-draw-character-byeol/yuna.png" width="33.33%" align="top" alt="akbun-draw-character-byeol yuna"></a><a href="./plugins/akbun-draw/skills/akbun-draw-character-byeol/SKILL.md"><img src="./imgs/akbun-draw-character-byeol/beomsu.png" width="33.33%" align="top" alt="akbun-draw-character-byeol beomsu"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-character-byeol/SKILL.md"><code>akbun-draw-character-byeol</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-dotori/SKILL.md"><img src="./imgs/akbun-draw-dotori.jpg" width="33.33%" align="top" alt="akbun-draw-dotori"></a><a href="./plugins/akbun-draw/skills/akbun-draw-template-cartoon-maru/SKILL.md"><img src="./imgs/akbun-draw-template-cartoon-maru.jpg" width="33.33%" align="top" alt="akbun-draw-template-cartoon-maru"></a><a href="./plugins/akbun-draw/skills/akbun-draw-mermaid-database-garam/SKILL.md"><img src="./imgs/akbun-draw-mermaid-database-garam.png" width="33.33%" align="top" alt="akbun-draw-mermaid-database-garam"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-dotori/SKILL.md"><code>akbun-draw-dotori</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-template-cartoon-maru/SKILL.md"><code>akbun-draw-template-cartoon-maru</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-mermaid-database-garam/SKILL.md"><code>akbun-draw-mermaid-database-garam</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-folk/SKILL.md"><img src="./imgs/akbun-draw-folk.jpg" width="33.33%" align="top" alt="akbun-draw-folk"></a><a href="./plugins/akbun-draw/skills/akbun-draw-camera/SKILL.md"><img src="./imgs/akbun-draw-camera.jpg" width="33.33%" align="top" alt="akbun-draw-camera"></a><a href="./plugins/akbun-draw/skills/akbun-draw-recap-nuri/SKILL.md"><img src="./imgs/akbun-draw-recap-nuri.jpg" width="33.33%" align="top" alt="akbun-draw-recap-nuri"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-folk/SKILL.md"><code>akbun-draw-folk</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-camera/SKILL.md"><code>akbun-draw-camera</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-recap-nuri/SKILL.md"><code>akbun-draw-recap-nuri</code></a></sub>

<a href="./plugins/akbun-draw/skills/akbun-draw-crumb/SKILL.md"><img src="./imgs/akbun-draw-crumb.jpg" width="33.33%" align="top" alt="akbun-draw-crumb"></a><a href="./plugins/akbun-draw/skills/akbun-draw-codeblock/SKILL.md"><img src="./imgs/akbun-draw-codeblock.png" width="33.33%" align="top" alt="akbun-draw-codeblock"></a><a href="./plugins/akbun-draw/skills/akbun-draw-motion-wax/SKILL.md"><img src="./imgs/akbun-draw-motion-wax.jpg" width="33.33%" align="top" alt="akbun-draw-motion-wax"></a>

<sub><a href="./plugins/akbun-draw/skills/akbun-draw-crumb/SKILL.md"><code>akbun-draw-crumb</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-codeblock/SKILL.md"><code>akbun-draw-codeblock</code></a> · <a href="./plugins/akbun-draw/skills/akbun-draw-motion-wax/SKILL.md"><code>akbun-draw-motion-wax</code></a></sub>

### akbun-draw-architecture 예시

<a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-vpc/SKILL.md"><img src="./imgs/akbun-drawio-vpc.png" width="33.33%" align="top" alt="akbun-drawio-vpc"></a><a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-elb-asg/SKILL.md"><img src="./imgs/akbun-drawio-elb-asg.png" width="33.33%" align="top" alt="akbun-drawio-elb-asg"></a><a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-db/SKILL.md"><img src="./imgs/akbun-drawio-db.png" width="33.33%" align="top" alt="akbun-drawio-db"></a>

<sub><a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-vpc/SKILL.md"><code>akbun-drawio-vpc</code></a> · <a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-elb-asg/SKILL.md"><code>akbun-drawio-elb-asg</code></a> · <a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-db/SKILL.md"><code>akbun-drawio-db</code></a></sub>

<a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-aws/SKILL.md"><img src="./imgs/akbun-drawio-aws-three-tier.png" width="33.33%" align="top" alt="akbun-drawio-aws 3-tier"></a><a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-aws/SKILL.md"><img src="./imgs/akbun-drawio-aws-hybrid.png" width="33.33%" align="top" alt="akbun-drawio-aws hybrid network"></a>

<sub><a href="./plugins/akbun-draw-architecture/skills/akbun-drawio-aws/SKILL.md"><code>akbun-drawio-aws</code></a> 3-tier · hybrid network</sub>

### akbun-presentation 예시

<a href="./plugins/akbun-presentation/skills/akbun-presentation-paper/SKILL.md"><img src="./imgs/akbun-presentation.png" width="33.33%" align="top" alt="akbun-presentation-paper"></a>

<sub><a href="./plugins/akbun-presentation/skills/akbun-presentation-paper/SKILL.md"><code>akbun-presentation-paper</code></a></sub>

### akbun-editvideo 예시

<a href="./plugins/akbun-editvideo/skills/akbun-edit-page-tour-lilac/SKILL.md"><img src="./imgs/akbun-edit-page-tour-lilac.jpg" width="33.33%" align="top" alt="akbun-edit-page-tour-lilac"></a><a href="./plugins/akbun-editvideo/skills/akbun-edit-quote-cards-lilac/SKILL.md"><img src="./imgs/akbun-edit-quote-cards-lilac.jpg" width="33.33%" align="top" alt="akbun-edit-quote-cards-lilac"></a><a href="./plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md"><img src="./imgs/akbun-edit-deck-motion.gif" width="33.33%" align="top" alt="akbun-edit-deck-motion"></a>

<sub><a href="./plugins/akbun-editvideo/skills/akbun-edit-page-tour-lilac/SKILL.md"><code>akbun-edit-page-tour-lilac</code></a> · <a href="./plugins/akbun-editvideo/skills/akbun-edit-quote-cards-lilac/SKILL.md"><code>akbun-edit-quote-cards-lilac</code></a> · <a href="./plugins/akbun-editvideo/skills/akbun-edit-deck-motion/SKILL.md"><code>akbun-edit-deck-motion</code></a></sub>

<a href="./plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md"><img src="./imgs/akbun-davinciresolve-explainer.gif" width="33.33%" align="top" alt="akbun-davinciresolve-explainer"></a><a href="./plugins/akbun-editvideo/skills/akbun-davinciresolve-motion-stamp/SKILL.md"><img src="./imgs/akbun-davinciresolve-motion-stamp.jpg" width="33.33%" align="top" alt="akbun-davinciresolve-motion-stamp"></a><a href="./plugins/akbun-editvideo/skills/akbun-edit-terminal-typing/SKILL.md"><img src="./imgs/akbun-edit-terminal-typing.jpg" width="33.33%" align="top" alt="akbun-edit-terminal-typing"></a>

<sub><a href="./plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/SKILL.md"><code>akbun-davinciresolve-explainer</code></a> · <a href="./plugins/akbun-editvideo/skills/akbun-davinciresolve-motion-stamp/SKILL.md"><code>akbun-davinciresolve-motion-stamp</code></a> · <a href="./plugins/akbun-editvideo/skills/akbun-edit-terminal-typing/SKILL.md"><code>akbun-edit-terminal-typing</code></a></sub>

<a href="./plugins/akbun-editvideo/skills/akbun-edit-collage/SKILL.md"><img src="./imgs/akbun-edit-collage.jpg" width="33.33%" align="top" alt="akbun-edit-collage"></a><a href="./plugins/akbun-editvideo/skills/akbun-edit-year-credits/SKILL.md"><img src="./imgs/akbun-edit-year-credits.jpg" width="33.33%" align="top" alt="akbun-edit-year-credits"></a>

<sub><a href="./plugins/akbun-editvideo/skills/akbun-edit-collage/SKILL.md"><code>akbun-edit-collage</code></a> · <a href="./plugins/akbun-editvideo/skills/akbun-edit-year-credits/SKILL.md"><code>akbun-edit-year-credits</code></a></sub>

### explainer 색 조합과 외부 디자인

`akbun-davinciresolve-explainer`는 호출할 때 색 조합을 고릅니다. 말하지 않으면 `night` 색이고, 도형은 `gouache`(손채색 질감, 붓 화살표)입니다. 색 값은 [palettes.jsonl](./plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/references/palettes.jsonl)에 있습니다. akbun 다크 발표 디자인처럼 다른 디자인은 그 디자인 원천의 토큰으로 만든 외부 디자인 파일로 받고, 디자인 값은 원천 한 곳에만 둡니다.

| 색 조합 | 색 | 미리보기 |
|---|---|---|
| `night` (기본) | 배경 `#202020`, 사람 `#9A9EA6`, 상자 `#F0A040` `#17F0D8` `#FF5F8F` `#91CCA3`, 강조 `#FFD84D` | <img src="./imgs/explainer-palette-night.jpg" alt="night" width="480"> |
| `apple-orchard` | 배경 `#E8E9E5`, `#796236` `#D2AF7D` `#6A8871` `#907C6C` | <img src="./imgs/explainer-palette-apple-orchard.jpg" alt="apple-orchard" width="480"> |
| `fiery-ocean` | 배경 `#FDF0D5`, `#780000` `#C1121F` `#003049` `#669BBC` | <img src="./imgs/explainer-palette-fiery-ocean.jpg" alt="fiery-ocean" width="480"> |
| 외부 디자인(akbun-presentation 토큰) | [tokens.json](./plugins/akbun-presentation/skills/akbun-presentation/references/tokens.json)의 색·선 굵기를 `scene.py design-from-tokens`로 옮김 | <img src="./imgs/explainer-design-tokens.jpg" alt="akbun-presentation 토큰" width="480"> |

색 조합이나 외부 디자인을 정해 호출하는 예입니다.

```text
$akbun-davinciresolve-explainer 이 대본을 fiery-ocean 색으로 만들어줘.
$akbun-davinciresolve-explainer 이 대본을 akbun 발표 디자인(akbun-presentation 토큰)으로 만들어줘.
```

## plugin 목록

표의 오른쪽 칸은 그 skill을 쓰면 좋은 상황입니다. skill 이름을 누르면 문서로 이동합니다. 그림 스킬을 고르는 자세한 기준은 [그림 스킬 매뉴얼](docs/manual_draw.md), 영상 편집 스킬은 [영상 편집 매뉴얼](docs/manual_editvideo.md)에 있습니다.

### akbun-writing

<details><summary>기술 글 쓰기, 문서 교정, 운영 공지</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-writing](./plugins/akbun-writing/skills/akbun-writing/) | 기술 블로그 글을 akbun 말투로 처음부터 쓸 때 |
| [akbun-writing-with-question](./plugins/akbun-writing/skills/akbun-writing-with-question/) | 독자가 질문을 따라가며 개념을 익히는 학습형 글이 필요할 때 |
| [akbun-writing-humanize](./plugins/akbun-writing/skills/akbun-writing-humanize/) | 내 목소리는 살리고 AI 티 나는 표현과 맞춤법·어법만 규칙대로 고치고 싶을 때 |
| [akbun-writing-manual-reference](./plugins/akbun-writing/skills/akbun-writing-manual-reference/) | 제품·도구의 사용자 매뉴얼을 목차·단계·스크린샷까지 갖춘 형식으로 대화하며 쓸 때 |
| [akbun-docs-review](./plugins/akbun-writing/skills/akbun-docs-review/) | 기술 문서의 용어가 들쭉날쭉하거나 사실 확인이 필요할 때 |
| [akbun-voice-diary](./plugins/akbun-writing/skills/akbun-voice-diary/) | 말로 한 하루를 일기로 남기고 공부 일정까지 잡고 싶을 때 |
| [akbun-thumbnail-review](./plugins/akbun-writing/skills/akbun-thumbnail-review/) | 올리기 전 유튜브 썸네일이 잘 읽히는지 점검할 때 |
| [akbun-markdown-to-html-pandoc](./plugins/akbun-writing/skills/akbun-markdown-to-html-pandoc/) | markdown 글을 블로그에 붙일 HTML로 바꿀 때 |
| [akbun-md-to-notion](./plugins/akbun-writing/skills/akbun-md-to-notion/) | markdown·Obsidian 문서를 Notion 페이지로 옮기거나 맞출 때 |

</details>

### akbun-draw

<details><summary>그림 프롬프트, 모션그래픽 영상, 만화</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-draw-motion-doodle](./plugins/akbun-draw/skills/akbun-draw-motion-doodle/) | 흰 종이 낙서 캐릭터가 연기하는 짧은 모션그래픽이 필요할 때 |
| [akbun-draw-code-window-lilac](./plugins/akbun-draw/skills/akbun-draw-code-window-lilac/) | 코드를 한 줄씩 타이핑하며 짚어 주는 영상 장면이 필요할 때 |
| [akbun-draw-motion-wax](./plugins/akbun-draw/skills/akbun-draw-motion-wax/) | 크레용으로 그린 장난감 같은 물체가 움직이는 손그림 애니메이션 장면이 필요할 때 |
| [akbun-draw-code-nari](./plugins/akbun-draw/skills/akbun-draw-code-nari/) | 터미널·AI 도구 화면 녹화에 화살표·라벨을 붙여 짚는 영상 장면이 필요할 때 |
| [akbun-draw-codeblock](./plugins/akbun-draw/skills/akbun-draw-codeblock/) | 코드블럭 사진이 필요하거나, 그 옆 아키텍처 그림에 핵심 코드를 화살표로 이어 보여 줄 때 |
| [akbun-draw-explain-sora](./plugins/akbun-draw/skills/akbun-draw-explain-sora/) | 어두운 배경 손채색 그림으로 비유·대화를 보여 주는 설명 장면이 필요할 때 |
| [akbun-draw-raon](./plugins/akbun-draw/skills/akbun-draw-raon/) | 연필 막대 인물로 개념을 일상 비유로 풀어 줄 때 |
| [akbun-draw-diagram-haru](./plugins/akbun-draw/skills/akbun-draw-diagram-haru/) | 시스템 구조·요청 흐름·시간순 메시지를 흰 바탕 다이어그램 SVG(요청하면 이미지 생성 프롬프트)로 만들 때 |
| [akbun-draw-bori](./plugins/akbun-draw/skills/akbun-draw-bori/) | 아늑한 배경 속 동글동글한 동물들의 일상 장면 그림이 필요할 때 |
| [akbun-draw-moss](./plugins/akbun-draw/skills/akbun-draw-moss/) | 굵은 잉크 선·단색 면에 강조색 하나만 칠한 엉뚱한 한 컷이 필요할 때 |
| [akbun-draw-dotori](./plugins/akbun-draw/skills/akbun-draw-dotori/) | 붓펜 선 2.5등신 캐릭터가 빈 미색 종이 위에 있는 일상툰 그림이 필요할 때 |
| [akbun-draw-wash](./plugins/akbun-draw/skills/akbun-draw-wash/) | 흰 종이 여백이 넓은 펜 선·수채 칠 동물 장면 그림이 필요할 때 |
| [akbun-draw-sena](./plugins/akbun-draw/skills/akbun-draw-sena/) | 사람 없는 장면을 바랜 옛 필름 사진처럼 담은 이미지가 필요할 때 |
| [akbun-draw-storybook-vintage](./plugins/akbun-draw/skills/akbun-draw-storybook-vintage/) | 사물·동물 장면을 옛 그림책 수채 삽화처럼 그린 이미지가 필요할 때 |
| [akbun-draw-folk](./plugins/akbun-draw/skills/akbun-draw-folk/) | 장면을 두꺼운 물감과 짙은 윤곽선의 소박한 유화처럼 그린 이미지가 필요할 때 |
| [akbun-draw-crumb](./plugins/akbun-draw/skills/akbun-draw-crumb/) | 사람·동물의 한 순간을 입력한 감정에 맞는 표정으로 흰 배경 위 크레용 낙서로 그린 이미지가 필요할 때 |
| [akbun-draw-gaon](./plugins/akbun-draw/skills/akbun-draw-gaon/) | 가는 펜 선으로 세부 많은 건물과 얼굴 없는 작은 인물이 있는 거리·장소 풍경을 낮이나 밤으로 그리고 싶을 때 |
| [akbun-draw-title-nib](./plugins/akbun-draw/skills/akbun-draw-title-nib/) | 이미 있는 그림에 옛 그림책 표지 같은 손글씨 제목을 그려 넣고 싶을 때 |
| [akbun-draw-title-pastel](./plugins/akbun-draw/skills/akbun-draw-title-pastel/) | 그림이나 사진 위에 크레용으로 덧그린 듯한 굵은 손글씨 제목을 넣고 싶을 때 |
| [akbun-draw-character-hana](./plugins/akbun-draw/skills/akbun-draw-character-hana/) | 1990년대 TV 셀 애니메이션 느낌의 오리지널 인물 그림이 필요할 때 |
| [akbun-draw-character-byeol](./plugins/akbun-draw/skills/akbun-draw-character-byeol/) | 직업·외모 같은 페르소나로 배경 없는 캐릭터 그림을 만들 때 |
| [akbun-draw-juno](./plugins/akbun-draw/skills/akbun-draw-juno/) | 여행지 거리를 무광 색감의 카메라 스냅 사진이나 고정 카메라 반복 영상으로 담고 싶을 때 |
| [akbun-draw-template-comedy](./plugins/akbun-draw/skills/akbun-draw-template-comedy/) | 다정한 제목과 그 뒤 웃긴 속사정을 보여 주는 개그 한 컷을 원하는 그림체로 만들 때 |
| [akbun-draw-template-cartoon](./plugins/akbun-draw/skills/akbun-draw-template-cartoon/) | 쓰던 그림체 그대로 4컷 만화·인스타툰·유튜브 커뮤니티 만화를 만들 때 |
| [akbun-draw-template-cartoon-maru](./plugins/akbun-draw/skills/akbun-draw-template-cartoon-maru/) | 짧은 일상 이야기를 말풍선 연출이 살아 있는 세로 인스타툰 캐러셀로 만들 때 |
| [akbun-draw-animation-dami](./plugins/akbun-draw/skills/akbun-draw-animation-dami/) | 짧은 이야기를 회화풍 세로 애니메이션 쇼츠로 만들 때 |
| [akbun-draw-learning-mono](./plugins/akbun-draw/skills/akbun-draw-learning-mono/) | 논문·학습 자료를 흑백 16:9 학습 이미지와 대본으로 바꿀 때 |
| [akbun-draw-recap-nuri](./plugins/akbun-draw/skills/akbun-draw-recap-nuri/) | 글·스크린샷·표를 거부감 없이 끝까지 읽히는 밝은 요약 카드 이미지로 정리할 때 |
| [akbun-draw-thumbnail-retro](./plugins/akbun-draw/skills/akbun-draw-thumbnail-retro/) | IT·여행 글과 영상의 썸네일을 레트로 포스터처럼 만들고 싶을 때 |
| [akbun-draw-thumbnail-doodle](./plugins/akbun-draw/skills/akbun-draw-thumbnail-doodle/) | 블로그·유튜브 썸네일을 낙서 그림체 한 장(16:9·4:3)으로 만들 때 |
| [akbun-draw-chalkboard](./plugins/akbun-draw/skills/akbun-draw-chalkboard/) | 시스템 구조·개념을 칠판 분필 그림체 16:9 SVG 한 장으로 설명 영상·슬라이드에 넣을 때 |
| [akbun-draw-mermaid-database-garam](./plugins/akbun-draw/skills/akbun-draw-mermaid-database-garam/) | DB 권한 실습(GRANT·소유자·Role)을 실제 SQL이 적힌 Mermaid 관계도로 보여 줄 때 |
| [akbun-mascot-whale](./plugins/akbun-draw/skills/akbun-mascot-whale/) | 다른 그림에 akbun 고래 마스코트를 같은 모습으로 넣어야 할 때 |
| [akbun-draw-camera](./plugins/akbun-draw/skills/akbun-draw-camera/) | 만화·일러스트 장면의 샷 크기와 카메라 높이를 고르거나 고쳐야 할 때 |

</details>

### akbun-draw-architecture

<details><summary>AWS·시스템 구조 다이어그램</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-drawio-vpc](./plugins/akbun-draw-architecture/skills/akbun-drawio-vpc/) | AWS VPC 구성을 draw.io에서 고칠 수 있는 다이어그램으로 남길 때 |
| [akbun-drawio-elb-asg](./plugins/akbun-draw-architecture/skills/akbun-drawio-elb-asg/) | VPC 그림 위에 ELB와 Auto Scaling group, EC2 배치를 draw.io 다이어그램으로 남길 때 |
| [akbun-drawio-aws](./plugins/akbun-draw-architecture/skills/akbun-drawio-aws/) | 요청·코드·AWS CLI 조회로 파악한 AWS 아키텍처를 공식 Reference Architecture 스타일 draw.io로 남길 때 |
| [akbun-drawio-db](./plugins/akbun-draw-architecture/skills/akbun-drawio-db/) | VPC subnet에 놓인 DB를 cluster와 instance로 구분해 draw.io 다이어그램으로 남길 때 |
| [akbun-draw-architecture](./plugins/akbun-draw-architecture/skills/akbun-draw-architecture/) | 시스템 경계와 데이터 흐름을 아키텍처 그림 한 장으로 보여 줄 때 |

</details>

### akbun-presentation

<details><summary>발표 덱과 대본</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-presentation-paper](./plugins/akbun-presentation/skills/akbun-presentation-paper/) | 논문형식(배경·방법·결과)으로 발표 덱과 대본을 만들 때 |
| [akbun-presentation](./plugins/akbun-presentation/skills/akbun-presentation/) | 다크 고정 디자인으로 발표 덱과 대본을 만들거나, 같은 디자인의 장면을 영상 도구로 넘길 때 |
| [akbun-presentation-visual](./plugins/akbun-presentation/skills/akbun-presentation-visual/) | 발표 슬라이드에 넣을 16:9 설명 그림이 필요할 때 |

</details>

### akbun-learning

<details><summary>개념 학습, 영상 대본, 발음, Anki</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-driven-learning](./plugins/akbun-learning/skills/akbun-driven-learning/) | 내가 이해한 내용을 확인받으며 개념을 파고들 때 |
| [akbun-describe-youtube-transcript](./plugins/akbun-learning/skills/akbun-describe-youtube-transcript/) | 유튜브 영상의 말을 한국어 대본으로 옮겨 읽고 싶을 때 |
| [akbun-describe-twitter-transcript](./plugins/akbun-learning/skills/akbun-describe-twitter-transcript/) | x.com 영상 내용을 대본으로 정리하고 싶을 때 |
| [akbun-learning-english](./plugins/akbun-learning/skills/akbun-learning-english/) | 영어 문장의 발음과 끊어 읽기를 익힐 때 |
| [akbun-learning-japanese](./plugins/akbun-learning/skills/akbun-learning-japanese/) | 일본어 문장의 발음과 읽기를 익힐 때 |
| [akbun-make-anki-japanese](./plugins/akbun-learning/skills/akbun-make-anki-japanese/) | 일본어 단어·문장 사진이나 PDF를 Anki 덱으로 만들 때 |
| [akbun-get-favorites](./plugins/akbun-learning/skills/akbun-get-favorites/) | 인상 깊게 본 유튜브 채널·영상·테크블로그 글을 다시 찾거나 추가할 때 |

</details>

### akbun-analysis

<details><summary>코드 변경 조사와 리뷰</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-analysis-git-whyandhow](./plugins/akbun-analysis/skills/akbun-analysis-git-whyandhow/) | 이 코드·PR이 왜, 어떻게 바뀌었는지 알아야 할 때 |
| [akbun-analysis-gitdiff-blast-radius](./plugins/akbun-analysis/skills/akbun-analysis-gitdiff-blast-radius/) | 머지 전에 이 변경이 어디를 깨뜨릴지 확인할 때 |
| [akbun-analysis-adversarial-review](./plugins/akbun-analysis/skills/akbun-analysis-adversarial-review/) | 코드나 주장이 정말 맞는지 반례로 흔들어 볼 때 |
| [akbun-analysis-token-credential](./plugins/akbun-analysis/skills/akbun-analysis-token-credential/) | 토큰·API 키를 누가 발급하고 누가 읽는지 따져 볼 때 |
| [akbun-analysis-review-cognitive-load](./plugins/akbun-analysis/skills/akbun-analysis-review-cognitive-load/) | 화면·문서·게임이 정보를 너무 많이 보여 무엇을 덜어낼지 정할 때 |

</details>

### akbun-agent-ops

<details><summary>agent 기억과 세션 맥락</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-memory-setup](./plugins/akbun-agent-ops/skills/akbun-memory-setup/) | agent가 기억할 구조를 처음 만들 때 |
| [akbun-recall](./plugins/akbun-agent-ops/skills/akbun-recall/) | 새 세션에서 이전 작업 맥락을 이어받을 때 |
| [akbun-reflect](./plugins/akbun-agent-ops/skills/akbun-reflect/) | 세션에서 배운 것을 skill이나 AGENTS.md에 남길 때 |
| [akbun-agentops-prune-comments](./plugins/akbun-agent-ops/skills/akbun-agentops-prune-comments/) | 문서나 코드와 어긋난 주석을 지울 때 |
| [akbun-clear-workfiles](./plugins/akbun-agent-ops/skills/akbun-clear-workfiles/) | AI 작업이 남긴 임시 파일·렌더 결과를 지워 디스크가 차지 않게 할 때 |

</details>

### akbun-pulse

<details><summary>GitHub·Readwise 하루·기간 요약</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [github-daily-pulse](./plugins/akbun-pulse/skills/github-daily-pulse/) | 오늘 GitHub에서 한 일을 복습 문서로 정리할 때 |
| [github-period-pulse](./plugins/akbun-pulse/skills/github-period-pulse/) | 한 기간의 GitHub 결과를 주간회의 브리프로 만들 때 |
| [readwise-daily-pulse](./plugins/akbun-pulse/skills/readwise-daily-pulse/) | 어제 Readwise에 쌓인 글을 한 번에 훑고 싶을 때 |

</details>

### akbun-editvideo

<details><summary>DaVinci Resolve 영상 편집</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-davinciresolve-saturation](./plugins/akbun-editvideo/skills/akbun-davinciresolve-saturation/) | 색이 바래 보여 채도를 조금 보충할 때 |
| [akbun-davinciresolve-make-subtitle](./plugins/akbun-editvideo/skills/akbun-davinciresolve-make-subtitle/) | 영상에 자막·챕터 제목을 넣거나 같은 모양의 자막을 다시 쓰고 싶을 때 |
| [davinciresolve-youtube-shorts](./plugins/akbun-editvideo/skills/davinciresolve-youtube-shorts/) | 긴 영상에서 세로 Shorts를 뽑아 렌더·업로드할 때 |
| [davinciresolve-style-project](./plugins/akbun-editvideo/skills/davinciresolve-style-project/) | 프로젝트 과정을 기록하는 diary형 영상의 편집 기준이 필요할 때 |
| [akbun-davinciresolve-explainer-dark-diagram](./plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-dark-diagram/) | 어두운 다이어그램 설명 영상을 만들고 내 녹음에 맞출 때 |
| [akbun-davinciresolve-explainer](./plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/) | 대본을 그림이 자막에 맞춰 튀어나오는 설명 영상으로 만들고, 색 조합·도형 스타일을 골라 쓰고 싶을 때 |
| [akbun-davinciresolve-motion-stamp](./plugins/akbun-editvideo/skills/akbun-davinciresolve-motion-stamp/) | 내레이션 영상의 사진 컷을 숫자·키워드 모션그래픽으로 바꿀 때 |
| [akbun-davinciresolve-narration-cleanup](./plugins/akbun-editvideo/skills/akbun-davinciresolve-narration-cleanup/) | 녹음한 내레이션이나 직접 편집한 녹음 클립의 숨소리·긴 쉼을 정리할 때 |
| [akbun-davinciresolve-publish-youtube](./plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/) | 완성한 타임라인을 Resolve에서 바로 YouTube에 올릴 때 |
| [akbun-video-postedit](./plugins/akbun-editvideo/skills/akbun-video-postedit/) | 직접 편집한 타임라인을 업로드 전에 내 편집 습관으로 검수받고 싶을 때 |
| [akbun-davinciresolve-prepare](./plugins/akbun-editvideo/skills/akbun-davinciresolve-prepare/) | 설명 영상 편집을 시작하기 전에 프로젝트와 트랙을 준비할 때 |
| [akbun-edit-page-tour-lilac](./plugins/akbun-editvideo/skills/akbun-edit-page-tour-lilac/) | 웹 페이지 스크린샷을 짚어 가며 설명할 때 |
| [akbun-edit-quote-cards-lilac](./plugins/akbun-editvideo/skills/akbun-edit-quote-cards-lilac/) | 인용 글 카드를 쌓고 형광펜으로 강조할 때 |
| [akbun-edit-deck-motion](./plugins/akbun-editvideo/skills/akbun-edit-deck-motion/) | 발표 덱처럼 단계로 나뉜 장면을 움직이는 설명 영상 편집본으로 만들 때 |
| [akbun-edit-collage](./plugins/akbun-editvideo/skills/akbun-edit-collage/) | 내레이션에 맞춰 종이 오림과 근거 자료로 짧은 설명 영상과 선택한 사운드 트랙을 만들 때 |
| [akbun-edit-docflip](./plugins/akbun-editvideo/skills/akbun-edit-docflip/) | 공식문서 여러 개를 근거로 드는 구간을 문서 인쇄물을 한 장씩 넘기며 해당 문장에 빨간 표시를 긋는 장면으로 만들 때 |
| [akbun-edit-newsprint](./plugins/akbun-editvideo/skills/akbun-edit-newsprint/) | 공식문서의 인용 문장을 신문 기사처럼 바꿔 형광펜으로 가리키고, 여러 문서의 같은 낱말을 매치컷으로 보여 줄 때 |
| [akbun-edit-year-credits](./plugins/akbun-editvideo/skills/akbun-edit-year-credits/) | 한 해의 사진·영상을 넘기며 그해 한 일을 영화 엔딩 크레딧처럼 올려 보내는 recap 영상을 만들 때 |
| [akbun-edit-terminal-typing](./plugins/akbun-editvideo/skills/akbun-edit-terminal-typing/) | 도구의 설치·사용 명령을 화면 녹화 없이 터미널에 타이핑하는 장면으로 보여 줄 때 |
| [akbun-edit-sound-design](./plugins/akbun-editvideo/skills/akbun-edit-sound-design/) | 편집한 영상에 음악 한 곡을 통째로 까는 대신 장면 감정에 맞춰 음악 조각·효과음 층을 설계하고 직접 믹스하고 싶을 때 |

</details>

### akbun-youtube

<details><summary>채널·영상 설정과 분석, 스토리보드</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-youtube-plan-channel-settings](./plugins/akbun-youtube/skills/akbun-youtube-plan-channel-settings/) | 채널을 만들거나 정비하며 설정표가 필요할 때 |
| [akbun-youtube-set-video-metadata](./plugins/akbun-youtube/skills/akbun-youtube-set-video-metadata/) | 올린 영상의 제목·설명·태그를 입력할 때 |
| [akbun-youtube-translate-title-description](./plugins/akbun-youtube/skills/akbun-youtube-translate-title-description/) | 제목·설명을 여러 언어로 등록할 때 |
| [akbun-youtube-set-languages-with-cdp](./plugins/akbun-youtube/skills/akbun-youtube-set-languages-with-cdp/) | Chrome 자동화로 영상의 기본 언어와 언어별 제목·설명·썸네일을 등록할 때 |
| [akbun-youtube-analyze-my-videos](./plugins/akbun-youtube/skills/akbun-youtube-analyze-my-videos/) | 내 영상들의 지표를 비교해 볼 때 |
| [akbun-youtube-analyze-my-style](./plugins/akbun-youtube/skills/akbun-youtube-analyze-my-style/) | 내 영상 스타일을 정리해 다음 영상에 쓰고 싶을 때 |
| [akbun-youtube-storyboard-dami](./plugins/akbun-youtube/skills/akbun-youtube-storyboard-dami/) | 아이디어나 글귀를 영상 스토리보드와 대본으로 만들 때 |
| [akbun-youtube-storyboard-dami-detail](./plugins/akbun-youtube/skills/akbun-youtube-storyboard-dami-detail/) | 만든 스토리보드로 녹화하거나 AI로 영상을 만들기 전에 컷마다 세부 지시가 필요할 때 |

</details>

### akbun-contentcreator

<details><summary>악분일상 영상 주제·대본·업로드 준비물(제목·블로그·쇼츠)</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-contentcreator-topic-finder](./plugins/akbun-contentcreator/skills/akbun-contentcreator-topic-finder/) | 다음 영상 주제를 공식 문서·보안 뉴스·블로그 인기 글에서 찾을 때 |
| [akbun-contentcreator-script-builder](./plugins/akbun-contentcreator/skills/akbun-contentcreator-script-builder/) | 옵시디언 공부 노트를 문제→예상→실험→결과 대본과 15초 훅으로 바꿀 때 |
| [akbun-contentcreator-review-script-yuja](./plugins/akbun-contentcreator/skills/akbun-contentcreator-review-script-yuja/) | 영상 대본을 시청자 기대 대 현실 기준으로 새로 쓰거나, 쓴 대본을 지적받아 고칠 때 |
| [akbun-contentcreator-motion-plan](./plugins/akbun-contentcreator/skills/akbun-contentcreator-motion-plan/) | 확정된 대본을 장면으로 나눠 모션그래픽 장면과 소재·프롬프트·전환을 장면 표로 정할 때 |
| [akbun-contentcreator-review-script-podo](./plugins/akbun-contentcreator/skills/akbun-contentcreator-review-script-podo/) | 대본을 보면서 질문을 받아 내 경험과 수치로 대본을 채우고 싶을 때 |
| [akbun-contentcreator-video-workflow](./plugins/akbun-contentcreator/skills/akbun-contentcreator-video-workflow/) | 대본 교정부터 편집, 업로드까지 영상 한 편의 단계를 차례로 진행할 때 |
| [akbun-contentcreator-publish-kit](./plugins/akbun-contentcreator/skills/akbun-contentcreator-publish-kit/) | 확정된 대본으로 제목·썸네일 문구, 티스토리 글, 쇼츠 대본을 한 번에 또는 골라서 만들 때 |

</details>

### akbun-thinking

<details><summary>생각할 때 지킬 원칙 모음</summary>

| skill | 이럴 때 쓰세요 |
|---|---|
| [akbun-thinking-holmes](./plugins/akbun-thinking/skills/akbun-thinking-holmes/) | 결론을 정해 두지 않고 증거부터 따져 원인을 찾을 때 |
| [akbun-thinking-dennett](./plugins/akbun-thinking/skills/akbun-thinking-dennett/) | 상대의 말이나 코드를 비판하기 전에 가장 합리적인 뜻으로 읽어야 할 때 |

</details>
