"""Points, levels, streaks, badges and topic progress for learners.

Everything here is worked out from the attempts already saved, so it can never
change a mark: the marking engine decides marks, and this module only reads them.
Nothing is stored apart from each class's leaderboard switch.

Rules, chosen to reward steady practice and improvement, not only top marks:
- Every marked drill earns practice points, plus one point per mark earned.
- Full marks earn a bonus, and so does beating your earlier best on a drill.
- Only the first DAILY_CAP attempts each day earn points, so rushing through
  drills to farm points does not pay.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

from ledgerdrills.curriculum import CAPS
from ledgerdrills.drills import DRILLS

PRACTICE_XP = 5        # for finishing a drill, whatever the score
FULL_MARKS_XP = 10     # bonus for full marks
IMPROVED_XP = 5        # bonus for beating your earlier best on the same drill
DAILY_CAP = 20         # attempts per day that earn points
LEVEL_STEP = 50        # level n starts at LEVEL_STEP * n * (n - 1) / 2 points

LEVEL_TITLES = (
    "Trainee bookkeeper", "Junior bookkeeper", "Bookkeeper", "Senior bookkeeper",
    "Accounts clerk", "Junior accountant", "Accountant", "Senior accountant",
    "Financial manager", "Chief financial officer",
)

# key, name, how to earn it, icon, colour class
BADGES = (
    ("first_drill", "First steps", "Finish your first drill.", "🌱", "green"),
    ("ten_drills", "Getting going", "Finish 10 drills.", "🚀", "blue"),
    ("fifty_drills", "Practice pro", "Finish 50 drills.", "🏅", "indigo"),
    ("full_marks", "Spot on", "Get full marks on a drill.", "🎯", "pink"),
    ("five_full", "Sharpshooter", "Get full marks on 5 different drills.", "💎", "purple"),
    ("comeback", "Comeback", "Beat your earlier score on a drill you got wrong before.", "💪", "orange"),
    ("streak_3", "On a roll", "Practise 3 days in a row.", "🔥", "orange"),
    ("streak_7", "Week warrior", "Practise 7 days in a row.", "⚡", "yellow"),
    ("explorer", "Explorer", "Try drills in 5 different topics.", "🧭", "teal"),
    ("topic_done", "Topic cleared", "Try every drill in one topic.", "✅", "green"),
    ("term_done", "Term complete", "Try every drill for one CAPS term in a grade.", "🏆", "yellow"),
)
BADGE_INFO = {b[0]: {"key": b[0], "name": b[1], "how": b[2], "icon": b[3], "colour": b[4]} for b in BADGES}


def tz_offset() -> timedelta:
    """Days roll over at local midnight. South Africa (UTC+2) unless APP_TZ_OFFSET_HOURS says otherwise."""
    try:
        return timedelta(hours=float(os.environ.get("APP_TZ_OFFSET_HOURS", "2")))
    except ValueError:
        return timedelta(hours=2)


def local_day(iso: str) -> date:
    stamp = datetime.fromisoformat(iso)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return (stamp.astimezone(timezone.utc) + tz_offset()).date()


def today() -> date:
    return (datetime.now(timezone.utc) + tz_offset()).date()


def level_for(xp: int) -> int:
    level = 1
    while LEVEL_STEP * (level + 1) * level // 2 <= xp:
        level += 1
    return level


def level_floor(level: int) -> int:
    return LEVEL_STEP * level * (level - 1) // 2


def level_title(level: int) -> str:
    return LEVEL_TITLES[min(level, len(LEVEL_TITLES)) - 1]


@dataclass
class Scored:
    drill_id: str
    day: date
    xp: int
    percent: float


@dataclass
class GameState:
    xp: int = 0
    level: int = 1
    title: str = LEVEL_TITLES[0]
    level_start: int = 0
    next_level: int = LEVEL_STEP
    level_percent: int = 0
    streak: int = 0
    best_streak: int = 0
    practised_today: bool = False
    attempts: int = 0
    badges: list[dict] = field(default_factory=list)
    scored: list[Scored] = field(default_factory=list)

    @property
    def badge_keys(self) -> set[str]:
        return {b["key"] for b in self.badges}

    def xp_since(self, day: date) -> int:
        return sum(s.xp for s in self.scored if s.day >= day)


def _streaks(days: set[date], now: date) -> tuple[int, int]:
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev is not None and d - prev == timedelta(days=1) else 1
        best = max(best, run)
        prev = d
    current = 0
    d = now if now in days else now - timedelta(days=1)
    while d in days:
        current += 1
        d -= timedelta(days=1)
    return current, best


def _groups(key) -> dict:
    groups: dict = {}
    for d in DRILLS.values():
        k = key(d)
        if k is not None:
            groups.setdefault(k, set()).add(d.id)
    return groups


def compute(attempts, now: date | None = None) -> GameState:
    """attempts: rows with drill_id, awarded, available, created_at, oldest first."""
    now = now or today()
    state = GameState()
    best: dict[str, float] = {}
    per_day: dict[date, int] = {}
    full: set[str] = set()
    comeback = False
    tried: set[str] = set()
    for a in attempts:
        day = local_day(a["created_at"])
        available = a["available"] or 0
        percent = a["awarded"] / available if available else 0.0
        before = best.get(a["drill_id"])
        improved = before is not None and before < 1 and percent > before
        per_day[day] = per_day.get(day, 0) + 1
        xp = 0
        if per_day[day] <= DAILY_CAP:
            xp = PRACTICE_XP + max(0, a["awarded"])
            if available and percent >= 1:
                xp += FULL_MARKS_XP
            if improved:
                xp += IMPROVED_XP
        comeback = comeback or improved
        if available and percent >= 1:
            full.add(a["drill_id"])
        best[a["drill_id"]] = max(percent, before or 0.0)
        tried.add(a["drill_id"])
        state.scored.append(Scored(a["drill_id"], day, xp, percent))

    state.attempts = len(state.scored)
    state.xp = sum(s.xp for s in state.scored)
    state.level = level_for(state.xp)
    state.title = level_title(state.level)
    state.level_start = level_floor(state.level)
    state.next_level = level_floor(state.level + 1)
    span = state.next_level - state.level_start
    state.level_percent = round(100 * (state.xp - state.level_start) / span) if span else 0
    state.streak, state.best_streak = _streaks(set(per_day), now)
    state.practised_today = now in per_day

    topics = _groups(lambda d: (d.grade, d.topic))
    terms = _groups(lambda d: (d.grade, CAPS[d.id].term) if d.id in CAPS else None)
    live = {d for d in tried if d in DRILLS}
    earned = {
        "first_drill": state.attempts >= 1,
        "ten_drills": state.attempts >= 10,
        "fifty_drills": state.attempts >= 50,
        "full_marks": bool(full),
        "five_full": len(full) >= 5,
        "comeback": comeback,
        "streak_3": state.best_streak >= 3,
        "streak_7": state.best_streak >= 7,
        "explorer": len({(DRILLS[d].grade, DRILLS[d].topic) for d in live}) >= 5,
        "topic_done": any(ids <= live for ids in topics.values()),
        "term_done": any(ids <= live for ids in terms.values()),
    }
    state.badges = [BADGE_INFO[k] for k, _n, *_ in BADGES if earned[k]]
    return state


def topic_progress(attempts) -> list[dict]:
    """Per grade, each topic's drills tried out of the total and the best average score."""
    best: dict[str, float] = {}
    for a in attempts:
        if a["available"]:
            best[a["drill_id"]] = max(best.get(a["drill_id"], 0.0), a["awarded"] / a["available"])
    grades: dict[int, list] = {}
    for (grade, topic), ids in sorted(_groups(lambda d: (d.grade, d.topic)).items()):
        done = [best[i] for i in ids if i in best]
        grades.setdefault(grade, []).append({
            "topic": topic,
            "total": len(ids),
            "tried": len(done),
            "percent": round(100 * len(done) / len(ids)),
            "best": round(100 * sum(done) / len(done)) if done else None,
            "next": next((i for i in sorted(ids) if i not in best), None),
        })
    return [{"grade": g, "topics": t, "tried": sum(x["tried"] for x in t), "total": sum(x["total"] for x in t)}
            for g, t in grades.items()]


def encouragement(awarded: int, available: int) -> str:
    """A friendly line for the results page. Mistakes are part of learning, so no line scolds."""
    p = awarded / available if available else 0
    if p >= 1:
        return "Full marks. Brilliant work!"
    if p >= 0.75:
        return "Great work. Fix the red rows and you've got it."
    if p >= 0.5:
        return "Good effort. Read the feedback, then try again with the same figures."
    return "Every mistake you make here is one you won't make in the exam. Read the feedback and have another go."


def first_name(name: str) -> str:
    """Leaderboards show first names only, because the learners are minors."""
    return (name or "").strip().split(" ")[0][:20] or "Learner"
