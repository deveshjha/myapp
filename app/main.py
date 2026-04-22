from datetime import datetime, timezone
from typing import Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Bhumi AI Core", version="0.1.0")


# In-memory stores for MVP prototype
MEMORY_STORE: Dict[str, Dict[str, str]] = {}
EVENT_STORE: Dict[str, List[dict]] = {}
SOS_STORE: List[dict] = []


class ConversationTurnRequest(BaseModel):
    session_id: str
    user_id: str
    user_message: str
    locale: str = "en-IN"
    channel: str = "mobile"
    role_mode: str = Field(default="auto", description="auto|senior|youth|professional|rural")


class ToolAction(BaseModel):
    tool: str
    args: dict
    reason: str


class ConversationTurnResponse(BaseModel):
    message: str
    tone: str
    language: str
    actions: List[ToolAction]
    follow_up: str | None = None
    safety: dict


class MemoryUpsertRequest(BaseModel):
    user_id: str
    key: str
    value: str
    consent_token: str
    ttl: int | None = None


class SOSEscalateRequest(BaseModel):
    user_id: str
    reason: str
    location: str | None = None
    preferred_contact_channel: str = "phone"


def _detect_tone(msg: str, role_mode: str) -> str:
    m = msg.lower()
    if any(w in m for w in ["help", "danger", "threat", "suicide", "kill"]):
        return "safety"
    if role_mode == "professional":
        return "professional"
    if role_mode in {"youth", "rural", "senior"}:
        return "supportive"
    return "casual"


def _suggest_actions(msg: str) -> List[ToolAction]:
    m = msg.lower()
    actions: List[ToolAction] = []
    if "remind" in m or "alarm" in m:
        actions.append(
            ToolAction(
                tool="task.create_reminder",
                args={"source": "conversation"},
                reason="User asked for reminder/alarm capability",
            )
        )
    if "order" in m or "offer" in m or "notification" in m:
        actions.append(
            ToolAction(
                tool="events.fetch_recent",
                args={"limit": 10},
                reason="User asked about app activity or status",
            )
        )
    return actions


def _generate_reply(req: ConversationTurnRequest) -> ConversationTurnResponse:
    tone = _detect_tone(req.user_message, req.role_mode)
    actions = _suggest_actions(req.user_message)

    if tone == "safety":
        message = (
            "I am with you. Let's slow down and breathe. "
            "If you are in immediate danger, please contact local emergency help now. "
            "I can also trigger SOS support for you."
        )
        safety = {"risk_level": "high", "flags": ["crisis_signal"]}
        follow_up = "Do you want me to trigger SOS right now?"
    elif req.role_mode == "professional":
        message = "Here is a structured update. I can fetch dashboard events and prepare action points."
        safety = {"risk_level": "low", "flags": []}
        follow_up = "Should I pull today's module-wise summary?"
    elif req.role_mode == "senior":
        message = "Namaste. Main aapke saath hoon. Aaram se batayein, main step-by-step madad karungi."
        safety = {"risk_level": "low", "flags": []}
        follow_up = "Kya main reminder laga doon?"
    elif req.role_mode == "rural":
        message = "Bilkul, seedhi baat karta hoon: kaam ke hisaab se aaj ka update aur reminder set kar dete hain."
        safety = {"risk_level": "low", "flags": []}
        follow_up = "Mausam aur kaam ka schedule bhi chahiye?"
    else:
        message = "Hey! I got you. I can check app activity, set reminders, and guide you in simple language."
        safety = {"risk_level": "low", "flags": []}
        follow_up = "Want a quick update from your app right now?"

    return ConversationTurnResponse(
        message=message,
        tone=tone,
        language=req.locale,
        actions=actions,
        follow_up=follow_up,
        safety=safety,
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "bhumi-ai-core"}


@app.post("/v1/conversation/turn", response_model=ConversationTurnResponse)
def conversation_turn(req: ConversationTurnRequest) -> ConversationTurnResponse:
    resp = _generate_reply(req)
    EVENT_STORE.setdefault(req.user_id, []).append(
        {
            "type": "conversation_turn",
            "session_id": req.session_id,
            "message": req.user_message,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    return resp


@app.post("/v1/memory/upsert")
def memory_upsert(req: MemoryUpsertRequest) -> dict:
    if not req.consent_token.strip():
        raise HTTPException(status_code=400, detail="consent_token required")
    MEMORY_STORE.setdefault(req.user_id, {})[req.key] = req.value
    return {"status": "stored", "user_id": req.user_id, "key": req.key}


@app.get("/v1/briefing/daily")
def daily_briefing(user_id: str) -> dict:
    user_memory = MEMORY_STORE.get(user_id, {})
    events = EVENT_STORE.get(user_id, [])[-10:]
    return {
        "user_id": user_id,
        "date_utc": datetime.now(timezone.utc).date().isoformat(),
        "memory": user_memory,
        "events": events,
        "recommendations": [
            "Review top 3 pending tasks",
            "Set morning reminder if not configured",
            "Enable SOS shortcut",
        ],
    }


@app.post("/v1/sos/escalate")
def sos_escalate(req: SOSEscalateRequest) -> dict:
    record = {
        "user_id": req.user_id,
        "reason": req.reason,
        "location": req.location,
        "preferred_contact_channel": req.preferred_contact_channel,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "queued_for_human_support",
    }
    SOS_STORE.append(record)
    return {"status": "ok", "sos_ticket": len(SOS_STORE), "details": record}
