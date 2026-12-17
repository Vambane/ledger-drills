"""Mock exam papers assembled from whatever drills are registered.

Shape follows the DBE Grade 12 Examination Guidelines (2021): each paper is
150 marks and 2 hours, with 3 to 5 compulsory questions. Grades 10 and 11 get a
proportionally shorter paper at the same pace (0.8 minutes per mark).

A paper is fully determined by (grade, paper, seed, registered drills): every
sub-question's seed is derived from the paper seed and the drill id, so the same
URL always rebuilds the same paper. No drill ids are listed here.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from typing import Mapping

from .curriculum import CAPS
from .drills import DRILLS
from .drills.base import Drill, Question
from .marking import MarkResult

# Target marks per grade. Grade 12 is the NSC shape; lower grades are proportional.
TARGET_MARKS = {10: 100, 11: 125, 12: 150}
MINUTES_PER_MARK = 120 / 150          # 2 hours for 150 marks
MAX_SECTIONS = 5                      # NSC papers have 3 to 5 questions
MAX_REPEATS = 3                       # same drill at most this often (with other figures)
MAX_ITEMS = 24                        # guard against tiny-mark drills flooding a paper


@dataclass
class PaperItem:
    number: str              # e.g. "1.2"
    prefix: str              # form-field prefix, e.g. "q1_2-"
    drill: Drill
    question: Question
    marks: int


@dataclass
class Section:
    number: int
    topic: str
    items: list[PaperItem] = field(default_factory=list)

    @property
    def marks(self) -> int:
        return sum(i.marks for i in self.items)


@dataclass
class Paper:
    grade: int
    paper: int
    seed: int
    target: int
    sections: list[Section]

    @property
    def items(self) -> list[PaperItem]:
        return [i for s in self.sections for i in s.items]

    @property
    def marks(self) -> int:
        return sum(s.marks for s in self.sections)

    @property
    def minutes(self) -> int:
        """Suggested time: the NSC pace applied to this paper's actual marks."""
        return max(1, round(self.marks * MINUTES_PER_MARK))


@dataclass
class ItemOutcome:
    item: PaperItem
    result: MarkResult


@dataclass
class PaperResult:
    paper: Paper
    outcomes: list[ItemOutcome]

    @property
    def awarded(self) -> int:
        return sum(o.result.awarded for o in self.outcomes)

    @property
    def available(self) -> int:
        return sum(o.result.available for o in self.outcomes)

    def section_totals(self) -> dict[int, tuple[int, int]]:
        totals: dict[int, tuple[int, int]] = {}
        for s in self.paper.sections:
            outs = [o for o in self.outcomes if o.item in s.items]
            totals[s.number] = (sum(o.result.awarded for o in outs),
                                sum(o.result.available for o in outs))
        return totals


def sub_seed(seed: int, drill_id: str, copy: int = 0) -> int:
    """Stable per-drill seed, independent of registration order and Python's hash salt."""
    digest = hashlib.sha256(f"{seed}:{drill_id}:{copy}".encode()).digest()
    return int.from_bytes(digest[:4], "big") % 10**6


def available_marks(drill: Drill, question: Question) -> int:
    """Marks a question carries: mark a blank answer and read the total available."""
    return drill.mark(question, {}).available


def candidates(grade: int, paper: int, registry: Mapping[str, Drill] | None = None) -> list[Drill]:
    registry = DRILLS if registry is None else registry
    return sorted((d for d in registry.values() if d.grade == grade and d.paper == paper),
                  key=lambda d: d.id)


def _topic_order(drills: list[Drill]) -> dict[str, tuple]:
    """CAPS order of topics: earliest term placement first, then the order of first appearance."""
    order: dict[str, tuple] = {}
    for d in sorted(drills, key=lambda d: d.id):
        placement = CAPS.get(d.id)
        key = (placement.term if placement else 5, d.topic)
        if d.topic not in order or key < order[d.topic]:
            order[d.topic] = key
    return order


def build_paper(grade: int, paper: int, seed: int,
                registry: Mapping[str, Drill] | None = None,
                target: int | None = None) -> Paper:
    """Pick drills (with derived seeds) until the paper is as close to the target as fits."""
    target = TARGET_MARKS.get(grade, 150) if target is None else target
    pool = candidates(grade, paper, registry)
    rng = random.Random(seed)
    order = pool[:]
    rng.shuffle(order)

    # Prefer covering at most MAX_SECTIONS topics, as a real paper has 3 to 5 questions.
    topics: list[str] = []
    for d in order:
        if d.topic not in topics:
            topics.append(d.topic)
    keep = set(topics[:MAX_SECTIONS])
    order = [d for d in order if d.topic in keep]

    chosen: list[tuple[Drill, Question, int]] = []
    copies: dict[str, int] = {}
    total = 0
    added = True
    while added and total < target and len(chosen) < MAX_ITEMS:
        added = False
        for d in order:
            n = copies.get(d.id, 0)
            if n >= MAX_REPEATS or len(chosen) >= MAX_ITEMS:
                continue
            q = d.generate(sub_seed(seed, d.id, n))
            m = available_marks(d, q)
            if m <= 0 or total + m > target:
                continue
            copies[d.id] = n + 1
            chosen.append((d, q, m))
            total += m
            added = True
            if total >= target:
                break

    rank = _topic_order([c[0] for c in chosen])
    by_topic: dict[str, list[tuple[Drill, Question, int]]] = {}
    for c in chosen:
        by_topic.setdefault(c[0].topic, []).append(c)
    sections: list[Section] = []
    for s_no, topic in enumerate(sorted(by_topic, key=lambda t: rank[t]), start=1):
        section = Section(s_no, topic)
        for i_no, (d, q, m) in enumerate(by_topic[topic], start=1):
            section.items.append(PaperItem(f"{s_no}.{i_no}", f"q{s_no}_{i_no}-", d, q, m))
        sections.append(section)
    return Paper(grade, paper, seed, target, sections)


def split_form(form: Mapping[str, str], prefix: str) -> dict[str, str]:
    """The part of a whole-paper POST that belongs to one question, prefix removed."""
    return {k[len(prefix):]: v for k, v in form.items() if k.startswith(prefix)}


def mark_paper(paper: Paper, form: Mapping[str, str]) -> PaperResult:
    form = dict(form.items())
    outcomes = [ItemOutcome(i, i.drill.mark(i.question, split_form(form, i.prefix)))
                for i in paper.items]
    return PaperResult(paper, outcomes)
