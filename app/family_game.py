"""Gamification for families: goals a parent sets, cheers, and the parent's own coach progress.

Like app/game.py, everything is worked out from rows already saved, and nothing here
can change a mark. Learner progress on a goal is read from the learner's attempts.

Rules for the parent ("coach") side, chosen to reward steady, kind support:
- Checking in on a learner's progress earns points once a day, and builds a check-in streak.
- Sending a cheer earns a few points (only the first CHEERS_A_DAY each day count).
- Setting a goal earns points, and much more when the learner reaches it.
- Marking a promised reward as given earns points too.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from . import game

CHECKIN_XP = 5
CHEER_XP = 2
CHEERS_A_DAY = 3
GOAL_SET_XP = 5
GOAL_MET_XP = 20
REWARD_XP = 5
COACH_STEP = 40

COACH_TITLES = (
    "New supporter", "Supporter", "Cheerleader", "Coach", "Head coach", "Study champion", "Family legend",
)

# key, name, how to earn it, icon name, colour class
COACH_BADGES = (
    ("first_checkin", "First look", "Check your learner's progress for the first time.", "eye", "green"),
    ("checkin_3", "Regular", "Check in 3 days in a row.", "flame", "orange"),
    ("checkin_7", "Steady support", "Check in 7 days in a row.", "bolt", "yellow"),
    ("first_cheer", "Cheer squad", "Send your first cheer.", "megaphone", "pink"),
    ("ten_cheers", "Number one fan", "Send 10 cheers.", "heart", "purple"),
    ("first_goal", "Goal setter", "Set your first goal.", "flag", "blue"),
    ("goal_met", "Team win", "Your learner reaches a goal you set.", "trophy", "yellow"),
    ("three_goals", "Dream team", "Your learners reach 3 goals you set.", "medal", "indigo"),
    ("reward_given", "Promise kept", "Mark a promised reward as given.", "gift", "teal"),
)

LEARNER_FAMILY_BADGES = (
    ("cheered_on", "Cheered on", "Get a cheer from your parent.", "heart", "pink"),
    ("goal_getter", "Goal getter", "Reach a goal your parent set.", "flag", "green"),
    ("three_goals", "Hat trick", "Reach 3 goals your parent set.", "trophy", "yellow"),
)

# kind, label, unit, smallest and largest target
GOAL_KINDS = (
    ("points", "Earn points", "points", 10, 2000),
    ("days", "Practise on different days", "days", 1, 31),
    ("drills", "Finish drills", "drills", 1, 200),
    ("full_marks", "Get full marks on different drills", "drills", 1, 50),
)
GOAL_INFO = {k: {"kind": k, "label": label, "unit": unit, "min": lo, "max": hi}
             for k, label, unit, lo, hi in GOAL_KINDS}
MAX_GOAL_DAYS = 31
MAX_ACTIVE_GOALS = 3

CHEER_PRESETS = (
    "Proud of you! Keep it up.",
    "Great streak. Don't break it!",
    "You've got this. One drill today?",
    "Well done on your hard work this week.",
    "Mistakes are how we learn. Have another go!",
)
MAX_CHEER = 140


def goal_progress(goal, attempts) -> dict:
    """How far a learner is on one goal. attempts: the learner's rows, oldest first."""
    start = date.fromisoformat(goal["starts_on"])
    end = date.fromisoformat(goal["ends_on"])
    state = game.compute(attempts)
    window = [s for s in state.scored if start <= s.day <= end]
    kind = goal["kind"]
    if kind == "points":
        value = sum(s.xp for s in window)
    elif kind == "days":
        value = len({s.day for s in window})
    elif kind == "drills":
        value = len(window)
    else:
        value = len({s.drill_id for s in window if s.percent >= 1})
    target = max(1, goal["target"])
    today = game.today()
    if goal["cancelled_at"]:
        status = "cancelled"
    elif value >= target:
        status = "reached"
    elif today > end:
        status = "missed"
    else:
        status = "active"
    info = GOAL_INFO.get(kind, GOAL_INFO["points"])
    return {
        **dict(goal),
        "value": min(value, target) if status == "reached" else value,
        "percent": min(100, round(100 * value / target)),
        "status": status,
        "label": info["label"],
        "unit": info["unit"],
        "days_left": max(0, (end - today).days + 1) if status == "active" else 0,
        "rewarded": bool(goal["reward_given_at"]),
    }


@dataclass
class CoachState:
    xp: int = 0
    level: int = 1
    title: str = COACH_TITLES[0]
    level_start: int = 0
    next_level: int = COACH_STEP
    level_percent: int = 0
    streak: int = 0
    best_streak: int = 0
    checked_in_today: bool = False
    cheers: int = 0
    goals_set: int = 0
    goals_met: int = 0
    rewards_given: int = 0
    badges: list[dict] = field(default_factory=list)

    @property
    def badge_keys(self) -> set[str]:
        return {b["key"] for b in self.badges}


def _level(xp: int) -> int:
    level = 1
    while COACH_STEP * (level + 1) * level // 2 <= xp:
        level += 1
    return level


def _floor(level: int) -> int:
    return COACH_STEP * level * (level - 1) // 2


def coach_state(checkin_days, cheer_times, goals, now: date | None = None) -> CoachState:
    """checkin_days: YYYY-MM-DD strings. cheer_times: ISO times. goals: goal_progress dicts."""
    now = now or game.today()
    state = CoachState()
    days = {date.fromisoformat(d) for d in checkin_days}
    per_day: dict[date, int] = {}
    cheer_xp = 0
    for t in cheer_times:
        day = game.local_day(t)
        per_day[day] = per_day.get(day, 0) + 1
        if per_day[day] <= CHEERS_A_DAY:
            cheer_xp += CHEER_XP
    real = [g for g in goals if g["status"] != "cancelled"]
    state.cheers = len(cheer_times)
    state.goals_set = len(real)
    state.goals_met = sum(1 for g in real if g["status"] == "reached")
    state.rewards_given = sum(1 for g in real if g["status"] == "reached" and g["rewarded"])
    state.xp = (CHECKIN_XP * len(days) + cheer_xp + GOAL_SET_XP * state.goals_set
                + GOAL_MET_XP * state.goals_met + REWARD_XP * state.rewards_given)
    state.level = _level(state.xp)
    state.title = COACH_TITLES[min(state.level, len(COACH_TITLES)) - 1]
    state.level_start = _floor(state.level)
    state.next_level = _floor(state.level + 1)
    span = state.next_level - state.level_start
    state.level_percent = round(100 * (state.xp - state.level_start) / span) if span else 0
    state.streak, state.best_streak = game._streaks(days, now)
    state.checked_in_today = now in days
    earned = {
        "first_checkin": bool(days),
        "checkin_3": state.best_streak >= 3,
        "checkin_7": state.best_streak >= 7,
        "first_cheer": state.cheers >= 1,
        "ten_cheers": state.cheers >= 10,
        "first_goal": state.goals_set >= 1,
        "goal_met": state.goals_met >= 1,
        "three_goals": state.goals_met >= 3,
        "reward_given": state.rewards_given >= 1,
    }
    state.badges = [badge_info(b) for b in COACH_BADGES if earned[b[0]]]
    return state


def badge_info(b) -> dict:
    return {"key": b[0], "name": b[1], "how": b[2], "icon": b[3], "colour": b[4]}


def learner_family_badges(cheers_received: int, goals) -> set[str]:
    met = sum(1 for g in goals if g["status"] == "reached")
    earned = {"cheered_on": cheers_received >= 1, "goal_getter": met >= 1, "three_goals": met >= 3}
    return {k for k, v in earned.items() if v}


def week_start(day: date) -> date:
    return day - timedelta(days=6)
