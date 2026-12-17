"""Grade 12 Paper 1: corporate governance, ethics and company concepts."""
from __future__ import annotations

from . import register
from ._g12p1 import placement
from ._g12p1_choice import ChoiceDrill


def _principle(text, correct, others, note):
    return (f"King Code principle involved: {text}", correct, others, 2, note)


POOL = [
    _principle("directors keep a large legal claim against the company from the shareholders.",
               "Transparency", ["Social responsibility", "Discipline"],
               "information that affects shareholders must be disclosed openly."),
    _principle("the factory releases waste into a river used by a nearby community.",
               "Social responsibility", ["Independence", "Transparency"],
               "a company must care for the community and environment it operates in."),
    _principle("a director who owns a supplier votes on that supplier's contract.",
               "Independence", ["Social responsibility", "Discipline"],
               "decisions must be free of personal interest; the director should declare it and "
               "step out of the vote."),
    _principle("the CEO refuses to explain to the AGM why the budget was overspent.",
               "Accountability", ["Social responsibility", "Independence"],
               "directors must answer for their decisions to shareholders."),
    _principle("small shareholders are not told about the AGM, but the large ones are.",
               "Fairness", ["Social responsibility", "Independence"],
               "all shareholders must be treated equally."),
    ("Who elects the directors of a public company?", "The shareholders at the AGM",
     ["The external auditors", "The JSE", "The directors themselves"], 1,
     "shareholders own the company and appoint directors to run it."),
    ("Main purpose of the King Code", "To guide good corporate governance",
     ["To set company tax rates", "To register new companies"], 1,
     "it sets out principles for running companies responsibly."),
    ("Which statement about a public company is correct?",
     "Its shares may be offered to the public and traded on a stock exchange",
     ["Its shares may never be offered to the public",
      "Its shareholders are personally liable for its debts"], 1,
     "public companies raise capital from the public, often through the JSE."),
    ("Limited liability means that",
     "shareholders can lose no more than what they paid for their shares",
     ["the company's debts are limited by law", "directors are never liable for anything"], 2,
     "the company is a separate legal person, so its debts are not the owners' debts."),
    ("Insider trading is",
     "dealing in shares using price-sensitive information the public does not have",
     ["buying shares through a stockbroker", "selling shares at a loss"], 2,
     "it is illegal because it is unfair to other investors."),
    ("A non-executive director",
     "is not involved in daily management and gives independent oversight",
     ["runs the daily operations of the company", "is the company's external auditor"], 2,
     "non-executive directors help the board stay independent of management."),
    ("Which professional body's code of conduct guides a chartered accountant (CA(SA))?",
     "SAICA", ["SARS", "JSE"], 1,
     "SAICA sets the code of conduct for chartered accountants; breaches can lead to "
     "disciplinary action."),
]


class CorporateGovernanceDrill(ChoiceDrill):
    id = "g12p1-corporate-governance"
    topic = "Companies: corporate governance and ethics"
    title = "Corporate governance, ethics and company concepts"
    POOL = POOL
    PICK = 6
    INSTRUCTIONS = "Choose the best answer for each item on governance, ethics and companies."
    INTRO_NOTE = ("King Code principles: social responsibility, transparency, accountability, "
                  "responsibility, discipline, independence and fairness.")


DRILL = register(CorporateGovernanceDrill())
placement(DRILL.id, 1, "Ethics and corporate governance: King Code, role of shareholders and "
          "directors, professional bodies")
