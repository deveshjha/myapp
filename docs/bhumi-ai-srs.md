# Bhumi AI Companion — Software Requirements Specification (SRS)

## 1) Document Control
- **Product**: Super App Conversational Core
- **Module Name**: **Bhumi AI** (user can rename)
- **Version**: 1.0
- **Date**: 2026-04-22
- **Region Priority**: India-first (multilingual, local slang support)
- **Goal**: Build a trusted, emotionally intelligent, voice-first companion that serves as the master orchestration layer across app modules and relevant external signals.

---

## 2) Vision & Objectives
Bhumi AI is the app's conversational "heart" and the primary interaction layer. It should:
1. Converse naturally in voice/text across multiple languages and tones.
2. Understand user context (age band, role, preferences, routines, emotional state) and adapt safely.
3. Monitor app events (orders, likes, requests, offers, reminders, tasks) and proactively explain them in simple language.
4. Support practical outcomes (reminders, wake-up, dashboard actions, SOS escalation, news/weather updates).
5. Maintain trust via privacy, transparency, and controlled personalization.
6. Route complex tasks to human support (with user consent) when needed.

---

## 3) Scope
### In Scope
- Voice + text assistant powered by LLM + TTS/STT + orchestration.
- Deep integration with all app modules via event bus and tool APIs.
- EQ-aware dialogue style adaptation.
- Reminder/alarm workflows, contextual nudges, and proactive assistant behaviors.
- Multilingual support with Indian language priority.
- Safety and abuse handling (de-escalation, boundary-aware responses).
- Role-aware answer depth (rural worker vs senior official, etc.).
- Cross-device continuity (mobile/web/voice devices).
- SOS and human handoff.

### Out of Scope (Phase 1)
- Fully autonomous external actions without explicit permissions.
- Medical/legal diagnosis (only informational + escalation).
- Perfect biometric identity assurance (voice-ID is probabilistic, never sole factor for high-risk actions).

---

## 4) Users & Personas
1. **Rural youth farm worker**: colloquial language, practical help, weather/work alerts.
2. **Senior citizen**: empathetic, slow pace, daughter-like supportive tone, reminders and wellbeing checks.
3. **Young social user**: fun, witty, bounded playful style, trend/news/reels summaries.
4. **Government/enterprise official**: formal concise mode, dashboard and structured insights.
5. **Women safety-focused user**: private mode, SOS confidence, human escalation.

---

## 5) Core Experience Principles
1. **Simple speech, smart backend**: technical complexity stays hidden.
2. **Consent-first personalization**: user controls memory and boundaries.
3. **Emotion without manipulation**: warm but not deceptive or coercive.
4. **Safety over engagement**: prioritize wellbeing and legal compliance.
5. **"One companion, many contexts"**: seamless across app modules/devices.

---

## 6) Functional Requirements

## FR-1 Conversational Engine (Master Core)
- Must support voice and text input/output.
- Must allow user-defined assistant name and persona preferences.
- Must handle casual chat, task commands, and app-navigation queries.
- Must support whisper/low-volume interactions where feasible.

### FR-2 Multilingual + Local Style
- Support English + Hindi in MVP; extensible to major Indian languages.
- Code-mix support (e.g., Hinglish).
- Local slang adaptation with safety filters.

### FR-3 Contextual Awareness Across App
- Ingest real-time app events: posts, reels, likes, comments, orders, requests, offers, messages, tasks.
- Explain events contextually and emotionally appropriate (e.g., order arrived, request pending).
- Summarize "what changed today".

### FR-4 Task Automation
- Set reminders, alarms, follow-ups, recurring routines.
- Wake-up workflows (voice alarm, motivational prompt, snooze controls).
- Create/check tasks across modules via orchestration tools.

### FR-5 Proactive Intelligence
- Weather/news alerts based on user location and interests.
- Daily briefing (events, tasks, urgent updates).
- Personalized education/onboarding for low-tech users.

### FR-6 Human Handoff & SOS
- Detect high-risk contexts (self-harm, violence threat, urgent safety issue).
- Offer instant SOS workflows and human-agent transfer.
- Preserve conversation context for support handoff (with consent and redaction policy).

### FR-7 Personal Memory Layer (Consent Bound)
- Store user-approved memory: family names, rituals, preferences, routines, important dates.
- Allow user to edit/delete memory at any time.
- Use memory only for better assistance and app experiences.

### FR-8 Abuse/Impersonation Handling
- If user becomes abusive/offensive: shift to calm, bounded, reduced-emotion mode.
- If voice mismatch suggests different speaker: ask verification question before sensitive actions.
- Detect prank/testing behavior and respond light-heartedly without policy breach.

### FR-9 Role-Adaptive Reasoning
- For practical users: concise, action-first responses.
- For professionals: structured, data-backed, dashboard-linked output.
- Auto-adjust complexity level based on interaction signals.

### FR-10 Companion Behaviors
- Light entertainment: stories, safe humor, humming stub/audio cue (copyright-safe non-lyric melody).
- Periodic wellbeing checks (opt-in).
- "Hello, sab theek?" style micro-conversations at configured times.

---

## 7) Non-Functional Requirements
1. **Latency**: P95 < 1.8s first token/text, P95 < 2.5s voice response start.
2. **Availability**: 99.9% for core assistant APIs.
3. **Scalability**: horizontally scalable event + inference orchestration.
4. **Privacy**: encrypted at rest/in transit; strict access controls.
5. **Security**: RBAC, audit logs, anomaly detection, secrets vault.
6. **Observability**: per-turn tracing, tool-call telemetry, safety event metrics.
7. **Reliability**: idempotent tool execution and retry with circuit breakers.
8. **Accessibility**: readable text, voice speed controls, low-bandwidth mode.

---

## 8) Safety, Policy, and Ethics
1. Never promise impossible confidentiality; be transparent: data usage is controlled and consent-based.
2. No romantic dependency exploitation or emotional coercion.
3. Prevent harmful instructions, illegal guidance, and exploitative sexual content.
4. For abuse: de-escalate, set boundaries, suggest pause/help resources.
5. For crisis signs: activate safety script and emergency options.
6. Child-safety and vulnerable-user safeguards mandatory.

---

## 9) Data Model (High-Level)
- **UserProfile**: age band, language prefs, tone prefs, consent flags.
- **MemoryItem**: key, value, confidence, source, user-approval, expiry.
- **EventFeedItem**: module, eventType, payload, priority, timestamp.
- **ConversationTurn**: input, intent, sentiment, output, tools-used.
- **SafetySignal**: abuse score, self-harm flag, impersonation risk.
- **ActionLog**: action requested, auth method, outcome.

---

## 10) System Architecture

```mermaid
flowchart LR
U[User Voice/Text] --> C[Client SDK]
C --> GW[Conversation Gateway]
GW --> ORCH[Bhumi Orchestrator]
ORCH --> LLM[LLM Reasoner]
ORCH --> STT[Speech-to-Text]
ORCH --> TTS[Text-to-Speech (ElevenLabs)]
ORCH --> MEM[Memory Service]
ORCH --> SAFE[Safety Engine]
ORCH --> TOOLS[Tool Router]
TOOLS --> APP[Super App Modules]
TOOLS --> EXT[External APIs: Weather/News]
ORCH --> BUS[Event Bus]
BUS --> APP
ORCH --> HUM[Human Support Console]
```

### Components
1. **Client SDK**: mic capture, local wake controls, notification surface.
2. **Conversation Gateway**: auth, rate limits, session routing.
3. **Bhumi Orchestrator**: intent parsing, tool decisions, persona/tone manager.
4. **LLM Layer**: primary reasoning model, fallback model.
5. **Speech Layer**: ElevenLabs TTS + selected STT provider(s).
6. **Memory Service**: consented user memory and retrieval.
7. **Safety Engine**: policy filtering, crisis routing, abuse boundary responses.
8. **Tool Router**: strictly scoped APIs to app modules.
9. **Event Bus**: asynchronous app event ingestion for proactive updates.
10. **Human Handoff Console**: live agent support with context transfer.

---

## 11) Integration Plan (Across App)

### Phase A — Foundation (4–6 weeks)
- Build Conversation Gateway + orchestration skeleton.
- Integrate STT/TTS and baseline multilingual prompting.
- Connect 3 critical modules: notifications, tasks, orders.

### Phase B — Companion Intelligence (6–8 weeks)
- Add memory consent center and personalization profiles.
- Add proactive briefings (weather/news/app events).
- Add abuse/impersonation/safety pipeline.

### Phase C — Advanced Assist (6–8 weeks)
- Role-adaptive professional mode + dashboard generation.
- Human handoff/SOS full flow.
- Cross-device continuity + edge optimizations.

### Phase D — India Scale-up
- Expand language packs and dialect tuning.
- Add region-specific rituals/calendar/personal culture templates.
- Continuous model tuning using audited feedback loops.

---

## 12) APIs and Contracts (Illustrative)

### POST /v1/conversation/turn
Input:
- session_id
- user_message | voice_blob
- locale
- channel

Output:
- assistant_text
- assistant_audio_url
- actions[]
- safety_state

### POST /v1/memory/upsert
- key, value, consent_token, ttl

### GET /v1/briefing/daily
- returns tasks, events, alerts, recommendations

### POST /v1/sos/escalate
- reason, location (optional), preferred contact channel

---

## 13) Prompting & Persona Controls
- Persona is parameterized (not hardcoded) by:
  - warmth level
  - humor level
  - formality
  - language style
  - boundary strictness
- Tone strategy by context:
  - senior support mode: patient, reassuring
  - youth casual mode: upbeat, bounded playful
  - professional mode: concise, structured

---

## 14) Quality & Evaluation
### Offline Eval
- Intent accuracy
- Tool call precision/recall
- Safety false negative rate
- Multilingual comprehension score

### Online KPIs
- D1/D30 assistant retention
- Task completion rate
- Reminder adherence
- User trust score (explicit)
- Human handoff resolution time

---

## 15) Edge Cases
1. No network -> degrade to local cached responses + retry queue.
2. STT uncertainty -> ask short clarification.
3. Contradictory user memory -> request confirmation.
4. High-risk request -> block + safe alternative + escalation option.
5. Shared device suspicion -> require step-up authentication for sensitive actions.

---

## 16) Compliance & Governance
- Consent ledger for memory and proactive monitoring scopes.
- Clear "Why I said this" explainability snippets.
- User data export/delete controls.
- Periodic red-team testing on emotional safety and misuse.

---

## 17) MVP Definition (Must-Have)
1. Voice/text conversation in English + Hindi.
2. App event awareness for notifications/tasks/orders.
3. Reminder + wake flow.
4. Basic memory with consent controls.
5. Safety + abuse handling + SOS button.
6. Human handoff for complex/high-risk cases.

---

## 18) Future Extensions
- On-device personalization model.
- Family mode (trusted contacts) with granular permissions.
- Agent marketplace (certified domain skills: farming, government schemes, health guidance).

