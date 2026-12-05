# Claude Code 마스터리 커리큘럼

> 목표: "세상에서 Claude Code를 가장 잘 이해한 사람"이 되기.
> 기준 문서: https://code.claude.com/docs/ko/overview (공식 문서 166페이지, 2026-09-06 기준 최신 버전 2.1.263)

---

## 0. 이 커리큘럼의 설계 원리

"가장 잘 이해한 사람"은 기능 목록을 외운 사람이 아니라 다음 네 가지를 갖춘 사람입니다.

| 축 | 의미 | 검증 방법 |
| --- | --- | --- |
| **모델(mental model)** | 에이전틱 루프, 컨텍스트 윈도우, 권한, 하네스가 왜 그렇게 설계됐는지 설명할 수 있다 | 문서를 보지 않고 아키텍처 도식을 그리고 남에게 가르칠 수 있다 |
| **실전(hands-on)** | 모든 확장 지점(CLAUDE.md, skills, hooks, MCP, subagents, plugins, SDK)을 직접 만들어 봤다 | 각 확장 지점마다 본인이 만든 산출물이 저장소에 있다 |
| **운영(operations)** | 팀·조직 규모로 배포하고, 비용·보안·권한을 통제할 수 있다 | 관리형 설정, 게이트웨이, CI 파이프라인을 실제로 구성해 봤다 |
| **최신성(currency)** | 매주 바뀌는 릴리스 내용을 추적하고 왜 바뀌었는지 안다 | 주간 What's New와 changelog를 읽고 요약을 남긴다 |

학습 원칙 세 가지:

1. **문서 → 실습 → 재현 가능한 산출물** 순서를 지킨다. 읽기만 하는 모듈은 없다.
2. **모든 실습은 Claude Code 자체로 한다.** 문서 페이지를 `claude`에게 읽히고, 질문하고, 만들게 한다. 도구를 배우는 가장 빠른 길은 도구로 도구를 배우는 것이다.
3. **컨텍스트 윈도우가 모든 것의 중심**이라는 사실을 매 단계에서 확인한다. 공식 모범 사례 문서가 명시하듯, 대부분의 패턴은 "컨텍스트는 빨리 차고, 차면 성능이 떨어진다"는 한 가지 제약에서 나온다.

전체 기간: 약 12주 (주 10시간 기준). 이미 개발자라면 1~2단계는 1주로 압축 가능.

---

## 1단계 · 기초 (1주차) — "루프를 몸으로 익힌다"

### 학습 목표
- Claude Code가 챗봇이 아니라 **에이전틱 하네스**라는 것을 체감한다.
- 세션, 체크포인트, 권한 모드의 기본 조작을 손에 익힌다.

### 읽을 문서
- 개요 `/docs/ko/overview`
- 빠른 시작 `/docs/ko/quickstart`
- Claude Code 작동 방식 `/docs/ko/how-claude-code-works` ← 이 단계의 핵심
- 용어집 `/docs/ko/glossary` (모르는 용어가 나올 때마다 다시 온다)
- 대화형 모드 `/docs/ko/interactive-mode`
- 체크포인팅 `/docs/ko/checkpointing`
- 세션 관리 `/docs/ko/sessions`

### 실습
1. 터미널, VS Code, 데스크톱 앱, 웹(claude.ai/code) 네 환경에 모두 설치·로그인한다. 같은 프로젝트를 네 곳에서 열어 CLAUDE.md와 설정이 공유됨을 확인한다.
2. 아무 오픈소스 저장소를 클론하고 "이 프로젝트의 로깅은 어떻게 동작해?" 같은 질문을 10개 던진다. 답을 얻는 동안 Claude가 어떤 도구를 어떤 순서로 쓰는지 기록한다.
3. 의도적으로 잘못된 방향으로 작업시키고 `Esc`, `Esc Esc`(/rewind), "undo that", `/clear`를 각각 써서 복구한다.
4. `Shift+Tab`으로 권한 모드 4종(Auto / Manual / Accept edits / Plan)을 순환하며 같은 작업을 시켜 차이를 관찰한다.
5. `/resume`, `claude --continue`, `--fork-session`, `/branch`로 세션을 이어가고 분기해 본다.

### 통과 기준
- 백지에 에이전틱 루프(컨텍스트 수집 → 행동 → 검증)와 "모델 + 도구 + 하네스" 구조를 그리고 5분 안에 설명할 수 있다.
- `~/.claude/projects/` 아래 JSONL 세션 파일을 열어 어떤 내용이 어떻게 저장되는지 말할 수 있다.

---

## 2단계 · 컨텍스트와 메모리 (2주차) — "가장 중요한 자원을 다스린다"

### 학습 목표
- 세션 시작 시 무엇이 컨텍스트에 로드되는지, 작업 중 무엇이 쌓이는지, 압축 시 무엇이 사라지는지 정확히 안다.
- CLAUDE.md를 "코드처럼" 관리하는 습관을 만든다.

### 읽을 문서
- 컨텍스트 윈도우 탐색 `/docs/ko/context-window` (인터랙티브 워크스루)
- 프롬프트 캐싱 `/docs/ko/prompt-caching`
- 프로젝트 기억 방식(CLAUDE.md, 자동 메모리) `/docs/ko/memory`
- `.claude` 디렉터리 탐색 `/docs/ko/claude-directory`
- 모범 사례 `/docs/ko/best-practices` ← 전체를 두 번 읽는다
- 비용 관리 `/docs/ko/costs` (토큰 절감 섹션)

### 실습
1. `/context`를 세션 시작 직후, 파일 10개 읽은 후, 압축 직후 세 번 찍어 표로 정리한다.
2. `/init`으로 CLAUDE.md를 만든 뒤 모범 사례의 "포함 / 제외" 표에 따라 절반으로 줄인다. 줄이기 전후로 같은 작업을 시켜 행동 차이를 기록한다. `/doctor`가 제안하는 삭제 항목도 확인한다.
3. CLAUDE.md에 "Compact Instructions" 섹션을 추가하고 `/compact focus on ...`을 실행해 무엇이 보존되는지 본다.
4. `@path/to/file` import 문법으로 CLAUDE.md를 여러 파일로 분리한다. 사용자 레벨(`~/.claude/CLAUDE.md`)과 프로젝트 레벨의 우선순위를 실험으로 확인한다.
5. 자동 메모리(MEMORY.md)가 어떤 내용을 스스로 저장하는지 1주일간 관찰한다. 처음 200줄/25KB 제한을 확인한다.
6. `/btw`로 부수 질문을 던지고 컨텍스트에 남지 않음을 확인한다.
7. `/cost`에서 프롬프트 캐시 적중률을 읽고, 캐시가 깨지는 조작(CLAUDE.md 수정, 모델 변경 등)을 해서 수치가 어떻게 변하는지 본다.

### 통과 기준
- "왜 CLAUDE.md는 짧아야 하는가"를 컨텍스트 비용과 지시 희석의 관점에서 설명할 수 있다.
- 압축(compaction)이 어떤 순서로 무엇을 버리는지(오래된 도구 출력 → 대화 요약) 말할 수 있다.

---

## 3단계 · 확장 지점 전부 만들어 보기 (3~5주차) — "하네스를 내 것으로 만든다"

이 단계가 커리큘럼의 중심입니다. 확장 기능 개요 `/docs/ko/features-overview`의 "목표에 맞는 기능 고르기"와 "컨텍스트 비용 이해하기"를 먼저 읽고, 각 기능이 언제 적절한지 판단 기준을 세운 뒤 하나씩 만듭니다.

### 3-A. Skills (3주차 전반)
- 문서: `/docs/ko/skills`
- 실습:
  1. `.claude/skills/<이름>/SKILL.md`로 지식형 skill(코딩 컨벤션)과 워크플로우형 skill(`$ARGUMENTS`를 받는 `/fix-issue`)을 각각 만든다.
  2. `disable-model-invocation: true`의 효과와 `skillOverrides` 설정을 실험한다.
  3. `/skill-doctor`(2.1.261 추가)로 안 쓰이는 skill을 감사한다.
  4. 번들 skill(`/code-review`, `/simplify`, `/security-review`, `/verify`)을 실제 diff에 적용해 본다.
- 통과 기준: skill이 언제 컨텍스트에 로드되는지(설명은 세션 시작, 본문은 호출 시) 설명할 수 있다.

### 3-B. Hooks (3주차 후반)
- 문서: 가이드 `/docs/ko/hooks-guide`, 참조 `/docs/ko/hooks`
- 실습:
  1. PostToolUse 훅으로 편집 후 자동 포맷터 실행.
  2. PreToolUse 훅으로 특정 폴더(예: migrations) 쓰기 차단.
  3. Stop 훅으로 "테스트 통과 전에는 턴을 끝내지 못하게" 하는 결정적 게이트를 만든다. 8회 연속 차단 후 강제 종료 규칙을 확인한다.
  4. SessionStart 훅으로 웹 세션용 환경 준비(의존성 설치).
  5. 2.1.251에 추가된 PreModelSwitch / PostModelSwitch 훅을 실험한다.
- 통과 기준: "CLAUDE.md는 권고, hooks는 강제"라는 차이를 예시와 함께 설명할 수 있다. 훅 이벤트 전체 목록과 각 입력 JSON 스키마를 말할 수 있다.

### 3-C. MCP (4주차 전반)
- 문서: 빠른 시작 `/docs/ko/mcp-quickstart`, 본문 `/docs/ko/mcp`
- 실습:
  1. `claude mcp add`로 HTTP 서버(Notion, GitHub 등)와 stdio 서버를 각각 연결한다.
  2. 스코프(local / project / user)별로 `.mcp.json`이 어디에 생기는지 확인한다.
  3. MCP 도구 검색(tool search)이 기본 동작임을 `/context`로 확인한다. 도구 정의가 지연 로드되는 이유를 컨텍스트 비용으로 설명한다.
  4. 직접 MCP 서버 하나를 만든다(Python FastMCP 또는 TypeScript SDK). 이 저장소에 있는 `mcp-builder` skill 사용.
- 통과 기준: MCP와 CLI 도구(`gh`, `aws`)의 컨텍스트 효율 차이를 설명하고, 어느 쪽을 쓸지 판단 기준을 말할 수 있다.

### 3-D. Subagents (4주차 후반)
- 문서: `/docs/ko/sub-agents`, 병렬 실행 `/docs/ko/agents`
- 실습:
  1. `.claude/agents/security-reviewer.md`처럼 도구·모델을 제한한 커스텀 서브에이전트를 만든다.
  2. 포크(fork) 서브에이전트와 새 컨텍스트 서브에이전트의 차이를 실험한다.
  3. Writer / Reviewer 패턴: 구현 세션과 검토 세션을 분리해 적대적 리뷰를 돌린다.
  4. 백그라운드 서브에이전트와 `SendMessage`로 이어가기를 써 본다.
- 통과 기준: "조사는 서브에이전트에, 구현은 메인에"라는 원칙을 컨텍스트 관점에서 설명할 수 있다.

### 3-E. Plugins (5주차 전반)
- 문서: 발견·설치 `/docs/ko/discover-plugins`, 생성 `/docs/ko/plugins`, 참조 `/docs/ko/plugins-reference`
- 실습:
  1. `/plugin`으로 코드 인텔리전스 플러그인을 설치하고 편집 후 타입 오류가 자동으로 보이는지 확인한다.
  2. 3-A~3-D에서 만든 skill, hook, agent, MCP 서버를 하나의 플러그인으로 묶는다.
  3. `claude plugin eval`로 플러그인 평가 스위트를 작성해 돌린다.
- 통과 기준: 플러그인 매니페스트 구조와 skill/hook/agent/MCP가 플러그인 안에서 어떻게 네임스페이스되는지 설명할 수 있다.

### 3-F. 설정·권한·샌드박스 (5주차 후반)
- 문서: 설정 `/docs/ko/settings`, 설정 참조 `/docs/ko/settings-reference`, 예시 `/docs/ko/settings-example`, 권한 `/docs/ko/permissions`, 권한 모드 `/docs/ko/permission-modes`, 샌드박스 `/docs/ko/sandboxing`, 샌드박스 환경 `/docs/ko/sandbox-environments`, 환경 변수 `/docs/ko/env-vars`, 도구 참조 `/docs/ko/tools-reference`, 명령어 `/docs/ko/commands`, CLI 참조 `/docs/ko/cli-reference`
- 실습:
  1. 설정 우선순위(관리형 → 명령줄 → local → project → user)를 같은 키를 다섯 곳에 다르게 넣어 실험으로 증명한다.
  2. `/permissions`에서 allow / ask / deny 규칙을 만들고 `Bash(npm test *)` 같은 패턴 문법을 익힌다. 2.1.259에서 개선된 Bash `Read()` deny 규칙 범위를 테스트한다.
  3. `/sandbox`를 켜고 네트워크·파일시스템 격리 밖으로 나가려는 명령이 어떻게 차단되는지 본다.
  4. `/debug-your-config`(설정 디버깅 문서)로 어떤 설정 파일이 실제로 적용됐는지 추적한다.
  5. 2.1.248의 `--restricted` 모드와 2.1.259의 `--permission-prompts none`을 무인 실행 시나리오에 적용해 본다.
- 통과 기준: 임의의 설정 키를 들으면 어느 파일에, 어느 스코프에, 어떤 우선순위로 들어가는지 즉답할 수 있다.

---

## 4단계 · 자동화와 스케일 (6~7주차) — "한 명의 나를 여러 명으로"

### 읽을 문서
- 헤드리스 실행 `/docs/ko/headless`
- 워크트리 `/docs/ko/worktrees`
- 크로스 세션 메시징 `/docs/ko/cross-session-messaging`
- 에이전트 뷰 `/docs/ko/agent-view`
- 에이전트 팀 `/docs/ko/agent-teams`
- 동적 워크플로우 `/docs/ko/workflows` + 블로그 "A harness for every task"
- 목표 유지 `/docs/ko/goal`
- 예약 실행 `/docs/ko/scheduled-tasks` (/loop), Routines `/docs/ko/routines`, 데스크톱 예약 `/docs/ko/desktop-scheduled-tasks`
- 채널 `/docs/ko/channels`, 채널 참조 `/docs/ko/channels-reference`
- 딥링크 `/docs/ko/deep-links`
- 아티팩트 `/docs/ko/artifacts`

### 실습
1. `claude -p` + `--output-format json / stream-json`으로 셸 파이프라인을 만든다. `--allowedTools`로 권한을 좁힌 배치 스크립트로 파일 50개 마이그레이션을 팬아웃한다.
2. `/batch`로 같은 작업을 서브에이전트 + 워크트리 + PR 자동 생성으로 수행하고, 1번과 비용·시간을 비교한다.
3. 워크트리 3개에서 세션 3개를 띄우고 크로스 세션 메시징으로 결과를 주고받는다.
4. 동적 워크플로우 스크립트(`pipeline`, `parallel`, `agent`)를 작성해 "리뷰 → 검증" 2단계 파이프라인을 돌린다. `workflow-authoring` skill 참고.
5. `/goal`로 "모든 테스트 통과"를 목표로 걸고 무인 실행이 어디서 멈추는지 관찰한다.
6. Routine 하나(매일 아침 PR 리뷰), 데스크톱 예약 작업 하나, `/loop` 하나를 각각 만들어 셋의 차이(실행 위치, 로컬 접근 가능 여부)를 표로 정리한다.
7. Telegram 또는 웹훅 채널을 연결해 외부 이벤트를 실행 중인 세션에 밀어 넣는다.

### 통과 기준
- "워크트리 / 크로스 세션 / 에이전트 뷰 / 에이전트 팀 / 동적 워크플로우" 다섯 병렬화 방식의 조정(coordination) 수준 차이를 한 장의 표로 설명할 수 있다.
- 무인 실행에서 검증 게이트를 어떻게 걸어야 하는지(프롬프트 → /goal → Stop 훅 → 검증 서브에이전트) 단계별로 설명할 수 있다.

---

## 5단계 · 플랫폼과 통합 (8주차) — "어디서든 같은 엔진"

### 읽을 문서
- 플랫폼 개요 `/docs/ko/platforms`
- VS Code `/docs/ko/vs-code`, JetBrains `/docs/ko/jetbrains`
- 데스크톱 `/docs/ko/desktop`, 웹 `/docs/ko/claude-code-on-the-web`, 클라우드 환경 `/docs/ko/cloud-environments`
- 원격 제어 `/docs/ko/remote-control`, 모바일 `/docs/ko/mobile`
- Chrome `/docs/ko/chrome`, 컴퓨터 사용 `/docs/ko/computer-use`
- Slack `/docs/ko/slack`, Claude Tag `/docs/ko/claude-tag`
- GitHub Actions `/docs/ko/github-actions`, GitLab CI/CD `/docs/ko/gitlab-ci-cd`, Code Review `/docs/ko/code-review`, ultrareview `/docs/ko/ultrareview`
- 보안 가이드 `/docs/ko/security-guidance`, 취약점 스캔 `/docs/ko/claude-security`
- 대규모 코드베이스 `/docs/ko/large-codebases`

### 실습
1. 로컬에서 시작한 세션을 원격 제어로 휴대폰에서 이어가고, 웹에서 시작한 세션을 `claude --teleport`로 터미널에 가져온다. `/desktop`으로 데스크톱 앱에도 넘긴다.
2. GitHub Actions에 Claude Code를 붙여 이슈 분류·PR 리뷰를 자동화하고, Code Review 앱을 켜서 둘의 역할 차이를 정리한다.
3. Chrome 연동으로 실제 웹앱을 디버깅하고 스크린샷 비교 검증 루프를 만든다.
4. Slack에서 `@Claude`로 버그 리포트를 던져 PR이 돌아오는 흐름을 완성한다.
5. 모노레포 하나에 계층형 CLAUDE.md, 디렉터리 스코프 skill, 경로 기반 권한을 설계한다.

### 통과 기준
- "실행 위치(로컬 / 클라우드 / 원격 제어)"와 "인터페이스"를 분리해서 설명하고, 어떤 작업을 어디로 보내야 하는지 판단할 수 있다.

---

## 6단계 · Agent SDK (9~10주차) — "하네스 자체를 만든다"

Claude Code를 가장 잘 이해하려면 Claude Code가 그 위에 지어진 SDK로 자신만의 에이전트를 만들어 봐야 합니다.

### 읽을 문서 (순서대로)
1. 개요 `/docs/ko/agent-sdk/overview`, 빠른 시작 `/docs/ko/agent-sdk/quickstart`
2. 에이전트 루프 동작 `/docs/ko/agent-sdk/agent-loop` ← 1단계에서 그린 도식과 대조한다
3. 세션 `/docs/ko/agent-sdk/sessions`, 외부 저장소 영속화 `/docs/ko/agent-sdk/session-storage`
4. 스트리밍 입력·출력 `/docs/ko/agent-sdk/streaming-vs-single-mode`, `/docs/ko/agent-sdk/streaming-output`, 구조화 출력 `/docs/ko/agent-sdk/structured-outputs`, 사용자 입력·승인 `/docs/ko/agent-sdk/user-input`
5. 커스텀 도구 `/docs/ko/agent-sdk/custom-tools`, MCP `/docs/ko/agent-sdk/mcp`, 도구 검색 `/docs/ko/agent-sdk/tool-search`, 서브에이전트 `/docs/ko/agent-sdk/subagents`
6. 시스템 프롬프트 수정 `/docs/ko/agent-sdk/modifying-system-prompts`, skills `/docs/ko/agent-sdk/skills`, plugins `/docs/ko/agent-sdk/plugins`
7. 권한 `/docs/ko/agent-sdk/permissions`, hooks `/docs/ko/agent-sdk/hooks`, 파일 체크포인팅 `/docs/ko/agent-sdk/file-checkpointing`, 비용 추적 `/docs/ko/agent-sdk/cost-tracking`, OpenTelemetry `/docs/ko/agent-sdk/observability`
8. 호스팅 `/docs/ko/agent-sdk/hosting`, 안전한 배포 `/docs/ko/agent-sdk/secure-deployment`
9. 레퍼런스: TypeScript `/docs/ko/agent-sdk/typescript`, Python `/docs/ko/agent-sdk/python`

### 실습
1. TypeScript와 Python 양쪽으로 최소 에이전트를 만들고 `canUseTool` 콜백으로 권한 흐름을 직접 구현한다.
2. 커스텀 도구 3개 + MCP 서버 1개 + 서브에이전트 1개를 갖춘 도메인 에이전트를 만든다(예: 이 저장소 맥락이라면 정책자금 진단 에이전트).
3. 세션을 외부 DB에 영속화하고 재개(resume)를 구현한다.
4. OpenTelemetry로 토큰·비용·도구 호출을 계측해 대시보드에 띄운다.
5. 컨테이너에 격리 배포하고 안전 배포 문서의 체크리스트를 전부 통과시킨다.

### 통과 기준
- CLI의 `/compact`, 권한 모드, hooks, skills가 SDK의 어느 옵션에 대응하는지 매핑 표를 만들 수 있다.
- "Claude Code CLI = Agent SDK + 터미널 UI + 기본 도구 세트"라는 관계를 실제 코드로 증명할 수 있다.

---

## 7단계 · 조직 운영 (11주차) — "혼자가 아니라 조직이 쓰게 한다"

### 읽을 문서
- 조직 설정 `/docs/ko/admin-setup`, 고급 설정 `/docs/ko/setup`, 인증 `/docs/ko/authentication`
- 관리형 설정 `/docs/ko/managed-settings`, 서버 관리형 설정 `/docs/ko/server-managed-settings`, 관리형 MCP `/docs/ko/managed-mcp`, 자동 모드 구성 `/docs/ko/auto-mode-config`
- 배포: 서드파티 개요 `/docs/ko/third-party-integrations`, 기능 가용성 `/docs/ko/feature-availability`, Bedrock / Vertex / Foundry / AWS 각 페이지, 네트워크 구성 `/docs/ko/network-config`, 기업 런처 `/docs/ko/corporate-launcher`, 개발 컨테이너 `/docs/ko/devcontainer`
- 게이트웨이: `/docs/ko/gateways`, Claude apps gateway 시리즈, LLM 게이트웨이 시리즈, 프로토콜 호환 가이드 `/docs/ko/llm-gateway-protocol`
- 셀프호스팅 환경 시리즈 (`/docs/ko/self-hosted-environments` ~ `-identity`)
- 사용량·비용: 모니터링 `/docs/ko/monitoring-usage`, 비용 `/docs/ko/costs`, 분석 `/docs/ko/analytics`
- 플러그인 배포: 마켓플레이스 `/docs/ko/plugin-marketplaces`, 의존성 `/docs/ko/plugin-dependencies`, 힌트 `/docs/ko/plugin-hints`, 추천 `/docs/ko/plugin-relevance`
- 보안·데이터: `/docs/ko/security`, `/docs/ko/data-usage`, `/docs/ko/zero-data-retention`, 법률·컴플라이언스 `/docs/ko/legal-and-compliance`
- 도입: 커뮤니케이션 키트 `/docs/ko/communications-kit`, 챔피언 키트 `/docs/ko/champion-kit`

### 실습
1. 관리형 설정 파일을 만들어 조직 정책(deny 규칙, 허용 MCP 서버, 모델 피커 제한)을 강제하고 `/status`에서 정책이 투명하게 보이는지(2.1.261) 확인한다.
2. 사설 플러그인 마켓플레이스를 만들어 3-E의 플러그인을 배포한다.
3. Bedrock 또는 Vertex 경유로 실행하고 기능 가용성 표에서 무엇이 빠지는지 실측한다.
4. LLM 게이트웨이 프로토콜 호환 가이드를 기준으로 간단한 프록시를 만들어 통과시킨다.
5. OpenTelemetry 지표로 팀 사용량 대시보드를 만들고 지출 한도를 건다.
6. 셀프호스팅 환경을 퀵스타트 → 프로덕션 배포 → E2E 테스트까지 한 번 돌린다.
7. 챔피언 키트를 바탕으로 사내 도입 발표 자료를 만든다.

### 통과 기준
- "어떤 설정은 사용자가 바꿀 수 있고 어떤 설정은 조직이 잠글 수 있는가"를 파일 위치와 함께 정확히 답할 수 있다.

---

## 8단계 · 최신성 유지와 기여 (12주차 이후, 영구 습관)

### 매주
- What's New 주간 노트(`/docs/ko/whats-new/`)와 changelog를 읽고 3줄 요약을 남긴다. 2026년 13주차부터 34주차까지의 백로그를 먼저 모두 읽는다.
- 새 기능 하나를 골라 실제로 써 보고 "왜 이 기능이 추가됐을까"를 컨텍스트·권한·병렬화 축 중 하나로 설명한다.

### 매월
- 본인 CLAUDE.md, skills, hooks를 감사한다. `/doctor`, `/skill-doctor`, `fewer-permission-prompts` skill을 돌린다.
- 문제 해결 문서 3종(`/docs/ko/troubleshooting`, `/docs/ko/troubleshoot-install`, `/docs/ko/errors`)을 다시 훑고 새 항목을 확인한다.

### 커뮤니티 기여
- 남을 가르친다. 이 커리큘럼으로 스터디를 이끌면 이해가 가장 빨리 굳는다.
- 플러그인을 공개 마켓플레이스에 올린다.
- 문서 오류·번역 오류를 발견하면 피드백한다(`SendFeedback` 도구, 2.1.247).

---

## 캡스톤 프로젝트 (택 1, 또는 전부)

| 프로젝트 | 검증하는 능력 |
| --- | --- |
| **A. 팀 표준 플러그인** | skills + hooks + agents + MCP를 묶어 마켓플레이스로 배포. 팀원 3명 이상이 설치해 실제로 쓰게 한다. |
| **B. 무인 야간 파이프라인** | Routine → 이슈 분류 → `/batch` 팬아웃 → 검증 서브에이전트 → PR 자동 생성. 사람 개입 없이 1주일 운영 후 비용 리포트 제출. |
| **C. SDK 기반 도메인 에이전트** | Agent SDK로 특정 업무(예: 정책자금 진단) 에이전트를 만들고 격리 배포 + OTel 계측까지 완료. |
| **D. 설명 문서/강의** | 에이전틱 루프, 컨텍스트, 권한, 확장 지점, 병렬화 다섯 주제로 각 20분 강의를 만든다. 남이 이해했으면 통과. |

---

## 자가 진단 루브릭 (각 항목 0~3점, 총 60점 만점, 50점 이상이면 "가장 잘 이해한 사람" 후보)

1. 에이전틱 루프와 하네스 구조를 그림으로 설명
2. 세션 JSONL과 체크포인트의 저장 구조 설명
3. 컨텍스트에 로드되는 것과 압축 순서 설명
4. 프롬프트 캐시가 깨지는 조건 나열
5. CLAUDE.md 포함/제외 판단 기준 적용
6. skill / hook / MCP / subagent / plugin 중 상황별 최적 선택
7. hook 이벤트 전체와 입력 스키마 암기
8. 권한 규칙 문법과 설정 우선순위 즉답
9. 샌드박스와 auto mode 분류기의 동작 원리 설명
10. 헤드리스 출력 형식 3종을 스크립트에서 파싱
11. 병렬화 5방식의 조정 수준 비교
12. 무인 실행 검증 게이트 4단계 설계
13. 원격 제어 / 웹 / 텔레포트 / 데스크톱 전환 실행
14. GitHub Actions와 Code Review 앱 역할 구분
15. SDK 옵션과 CLI 기능 매핑
16. 관리형 설정으로 조직 정책 강제
17. 게이트웨이·서드파티 제공자별 기능 가용성 실측
18. OTel 기반 비용·사용량 계측
19. 최근 8주 릴리스의 주요 변경 3개 이상 설명
20. 남에게 가르쳐서 이해시킨 경험

---

## 부록 A. 이 커리큘럼을 Claude Code로 진행하는 방법

```text
# 각 모듈 시작 시
claude
> /docs/ko/how-claude-code-works 페이지를 WebFetch로 읽고, 핵심 개념 5개를 뽑아 나에게 퀴즈를 내줘.
> 틀린 답에 대해서는 문서의 근거 문단을 인용해서 설명해줘.

# 실습 산출물 검증
> 방금 만든 .claude/hooks 설정이 문서 기준으로 올바른지 검토하고, 잘못된 부분을 고쳐줘.

# 주간 최신성
> https://code.claude.com/docs/en/changelog 에서 이번 주 릴리스를 읽고, 내 워크플로우에 영향을 주는 변경만 골라 설명해줘.
```

## 부록 B. 필수 명령어 치트시트

| 명령 | 용도 |
| --- | --- |
| `/init`, `/doctor`, `/skill-doctor` | 초기화, 설정 진단, skill 감사 |
| `/context`, `/cost`, `/usage` | 컨텍스트·비용·사용량 확인 |
| `/clear`, `/compact <focus>`, `/rewind`, `/btw` | 컨텍스트 관리 |
| `/permissions`, `/sandbox`, `/status` | 권한·격리·정책 확인 |
| `/model`, `/fast`, `/advisor` | 모델 선택, 빠른 모드, 어려운 결정 에스컬레이션 |
| `/resume`, `/rename`, `/branch`, `--continue`, `--fork-session`, `--teleport` | 세션 관리·이동 |
| `/plugin`, `/hooks`, `/mcp` | 확장 관리 |
| `/batch`, `/goal`, `/loop`, `/schedule` | 스케일·자동화 |
| `/diff`, `/verify`, `/code-review`, `/security-review` | 검증 |
| `claude -p ... --output-format json` | 헤드리스 실행 |
| `claude agents`, `claude --permission-mode plan` | 에이전트 뷰, 계획 모드 시작 |
