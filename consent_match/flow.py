"""Consent Match: a both-or-nothing consent flow for two people introduced to each other.

Every step needs a yes from BOTH people. One no at any step stops the match for good
and deletes everything gathered so far.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional


class Step(str, Enum):
    CHECK = "check"      # may we run a public profile check on you?
    REVIEW = "review"    # here is your own summary; edit or remove anything
    SHARE = "share"      # may we share your (edited) summary with the other person?
    IDEAS = "ideas"      # may we list ways you two could earn money together?
    DONE = "done"
    STOPPED = "stopped"


ORDER = [Step.CHECK, Step.REVIEW, Step.SHARE, Step.IDEAS]

ASK = {
    Step.CHECK: ("Before anything else: may I look up your public professional profile "
                 "(LinkedIn, company site, public business records, news)? Nothing personal, "
                 "no family, no home address. Reply yes or no."),
    Step.REVIEW: ("Here is the summary I wrote about you. Edit or delete anything you like, "
                  "then reply yes when it is right, or no to stop."),
    Step.SHARE: ("May I share your approved summary with {other}? They see only what you approved. "
                 "Reply yes or no."),
    Step.IDEAS: ("Last step: may I list the ways you and {other} could earn money together, "
                 "using both approved summaries? Reply yes or no."),
}


class Stopped(Exception):
    pass


@dataclass
class Match:
    a: str
    b: str
    step: Step = Step.CHECK
    answers: Dict[str, Dict[str, bool]] = field(default_factory=dict)
    summaries: Dict[str, str] = field(default_factory=dict)
    ideas: Optional[str] = None
    log: list = field(default_factory=list)

    def other(self, who: str) -> str:
        if who not in (self.a, self.b):
            raise ValueError(f"{who} is not part of this match")
        return self.b if who == self.a else self.a

    def question_for(self, who: str) -> str:
        self._live()
        return ASK[self.step].format(other=self.other(who))

    def answer(self, who: str, yes: bool) -> Step:
        self._live()
        self.other(who)
        self.answers.setdefault(self.step.value, {})[who] = bool(yes)
        self.log.append((self.step.value, who, bool(yes)))
        if not yes:
            return self.stop(f"{who} said no at {self.step.value}")
        got = self.answers[self.step.value]
        if got.get(self.a) and got.get(self.b):
            i = ORDER.index(self.step)
            self.step = ORDER[i + 1] if i + 1 < len(ORDER) else Step.DONE
        return self.step

    def allowed(self, action: Step) -> bool:
        """True only when both people said yes to `action`."""
        got = self.answers.get(action.value, {})
        return self.step != Step.STOPPED and bool(got.get(self.a) and got.get(self.b))

    def set_summary(self, who: str, text: str) -> None:
        self._live()
        if not self.allowed(Step.CHECK):
            raise Stopped("no public profile check without both yeses")
        self.other(who)
        self.summaries[who] = text

    def shared_view(self, viewer: str) -> str:
        if not self.allowed(Step.SHARE):
            raise Stopped("nothing is shared until both say yes to sharing")
        return self.summaries.get(self.other(viewer), "")

    def set_ideas(self, text: str) -> None:
        if not self.allowed(Step.IDEAS):
            raise Stopped("no money ideas until both say yes")
        self.ideas = text

    def stop(self, reason: str) -> Step:
        self.summaries.clear()
        self.ideas = None
        self.step = Step.STOPPED
        self.log.append(("stopped", reason, False))
        return self.step

    def _live(self):
        if self.step == Step.STOPPED:
            raise Stopped("this match was stopped; nothing more happens")
