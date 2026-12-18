# 2-minute 35-second live demo script

Record the browser at 1280×720 or larger, using the live mode and an actual Gemini key. Keep the mode chip visible. Record using your normal screen recorder or OBS, export MP4. The offline reference trace is useful for rehearsing but should be replaced by a real model run for judging.

| Time | Screen / action | Narration (Korean) |
|---|---|---|
| 0:00–0:15 | Start dashboard; show Minji's goal and scope | 프리랜서 개발자 민지는 금요일 출시를 앞두고 있습니다. 고객의 작은 추가 요청이 몇 시간의 무급 작업으로 이어질 수 있습니다. ScopeSignal은 그 변화를 먼저 알아차립니다. |
| 0:15–0:45 | Receive e01; reveal source and draft | 결제 기능 요청이 도착하자 Deep Agents가 원문, 프로젝트 합의 범위, 이전 이력을 읽습니다. 추가 작업은 8시간, 72만 원이며 남은 시간보다 3시간이 더 필요합니다. 합의 범위와 근거가 포함된 회신 초안이 준비됩니다. |
| 0:45–1:00 | Receive e02 | 고객이 같은 요청을 다른 표현으로 반복합니다. 이미 확인한 사항이므로 새 초안이나 알림을 만들지 않습니다. |
| 1:00–1:25 | Receive e03; inspect old record superseded then new record | 고객은 결제를 취소하고 분석 기능만 요청합니다. 기존 초안을 폐기하고, 2시간 18만 원짜리 새로운 초안을 준비합니다. |
| 1:25–1:40 | Decline quote; inspect outbox | 민지가 거절하면 해당 결정을 기억합니다. 승인 없이 메시지는 전송되지 않습니다. 이후 같은 요청도 다시 올리지 않습니다. |
| 1:40–2:00 | Replay e04–e09; point to silence, cancellation, hold | 합의된 수정이나 감사 메시지에는 개입하지 않고, 취소는 기존 초안에 반영합니다. 근거가 없는 새로운 기능은 확인이 필요하다고 표시합니다. |
| 2:00–2:20 | Replay e10; show courtesy allowance 3h; compare e03 | 같은 분석 기능도 민지의 무료 지원 허용 시간이 3시간으로 바뀌면 조용히 넘어갑니다. 시간과 목표를 반영한 개인화입니다. |
| 2:20–2:35 | Expand evidence & tool calls, show trace file | 판단의 근거, 도구 조회, 최종 상태와 사용자 거절까지 모두 기록합니다. ScopeSignal은 고객 관계와 개발자의 시간을 함께 지켜줍니다. |

## Final artifact checklist

- `ScopeSignal-explanation.pdf` — ten pages.
- `ScopeSignal-offline-demo.mov` — short offline-reference walkthrough; replace with live screen recording after successful Gemini replay.
- Source repository fixed commit or source ZIP including README and examples.
- `offline-traces.json` — genuine offline policy run with 11 records. `live-traces.json` must be generated after configuring a provider.
- Document the newly implemented scope and known limitations (PDF page 10, README).
- Verify live trace statuses and video duration; upload through the registered AIFactory account before 2026-12-21 20:00 KST.
