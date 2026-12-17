"""Choice-only drill base for Grade 12 Paper 1 theory topics (audit, governance)."""
from __future__ import annotations

from ._g12p1 import Built, FieldsDrill, rng_for


class ChoiceDrill(FieldsDrill):
    """Picks items from POOL: (prompt, correct option, other options, marks, note)."""
    POOL: list[tuple[str, str, list[str], int, str]] = []
    PICK = 5
    INSTRUCTIONS = ""
    INTRO_NOTE = ""

    def build(self, seed: int) -> Built:
        rng = rng_for(seed)
        items = rng.sample(self.POOL, self.PICK)
        choices, options, notes = {}, {}, []
        for i, (prompt, correct, others, marks, note) in enumerate(items):
            key = f"item_{i + 1}"
            opts = [correct] + list(others)
            rng.shuffle(opts)
            choices[key] = (f"({i + 1}) {prompt}", correct, marks)
            options[key] = opts
            notes.append(f"({i + 1}) {correct}: {note}")
        q = self.question(seed, instructions=self.INSTRUCTIONS, facts=[], specs=[],
                          choices=choices, options=options,
                          notes=" ".join([self.INTRO_NOTE] + notes).strip())
        return Built(q, [], choices, {})
