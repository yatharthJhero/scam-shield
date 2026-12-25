"""Step 7: turn signals (the rules' and the model's) into one risk level.

    score = sum over groups of min(sum of weights in the group, group cap)
    level      = the higher of level(score) and any floor set by a very strong sign

The model's opinion is a signal in its own group. Its cap keeps "model + one weak sign" below
the High threshold, so High always needs real evidence from the rules.

See docs/DECISIONS.md for why it is built this way.
"""

from collections import defaultdict

from app.engine.rule_catalog import COMBO_AUTHORITY, COMBO_BANK_LINK, COMBO_JOB_FEE, COMBO_LURE_FEE
from app.engine.types import RiskLevel, ScamType, Signal, Verdict

HIGH_THRESHOLD = 55
SUSPICIOUS_THRESHOLD = 25

# Similar signs share a limit, so repeating the same idea does not inflate the score.
GROUP_CAPS = {
    "secret": 75, "account_claim": 22, "threat": 40, "authority": 14, "secrecy": 26, "money": 48,
    "impersonation": 28, "urgency": 9, "app": 45, "returns": 48, "contact": 14, "job": 32, "lure": 34,
    "url": 54, "url_minor": 16, "upi": 26, "disguise": 18, "combo": 41, "model": 40,
}  # fmt: skip
_ORDER = {
    RiskLevel.NOT_ENOUGH_INFO: 0, RiskLevel.NO_STRONG_SIGNS: 1, RiskLevel.SUSPICIOUS: 2, RiskLevel.HIGH: 3,
}  # fmt: skip


def keep_meaningful(signals: list[Signal]) -> list[Signal]:
    """Drop supporting signs that have nothing to support: urgency alone is not a warning."""
    if any(not s.supporting for s in signals):
        return signals
    return []


def find_combinations(signals: list[Signal]) -> list[Signal]:
    ids = {s.id for s in signals}
    groups = {s.group for s in signals}
    combos: list[Signal] = []
    if "authority" in groups and (
        ("threat" in groups and ("money" in groups or "secrecy" in groups))
        or ("secrecy" in groups and "money" in groups)
    ):
        combos.append(COMBO_AUTHORITY.to_signal())
    if "job" in groups and "advance_fee" in ids:
        combos.append(COMBO_JOB_FEE.to_signal())
    elif ("lure" in groups or "returns" in groups) and "advance_fee" in ids:
        combos.append(COMBO_LURE_FEE.to_signal())
    account_warning = ids & {"kyc_problem", "account_block_threat", "disconnection_threat"}
    if account_warning and (groups & {"url", "url_minor"} or "contact" in groups):
        combos.append(COMBO_BANK_LINK.to_signal())
    return combos


def total_score(signals: list[Signal]) -> int:
    per_group: dict[str, int] = defaultdict(int)
    for signal in signals:
        per_group[signal.group] += signal.weight
    return sum(min(total, GROUP_CAPS[group]) for group, total in per_group.items())


def pick_type(signals: list[Signal]) -> ScamType | None:
    """Each sign votes for its types with its weight. The first type listed counts most."""
    votes: dict[ScamType, float] = defaultdict(float)
    for signal in signals:
        for position, scam_type in enumerate(signal.types):
            votes[scam_type] += signal.weight * (1.0 if position == 0 else 0.6)
    if not votes:
        return ScamType.OTHER if signals else None
    # A link is how a scam is delivered, so prefer the story behind it when there is one.
    if ScamType.PHISHING_LINK in votes and len(votes) > 1:
        votes[ScamType.PHISHING_LINK] *= 0.7
    return max(votes, key=lambda t: votes[t])


def level_for(score: int) -> RiskLevel:
    if score >= HIGH_THRESHOLD:
        return RiskLevel.HIGH
    return RiskLevel.SUSPICIOUS if score >= SUSPICIOUS_THRESHOLD else RiskLevel.NO_STRONG_SIGNS


def combine(found: list[Signal], enough_text: bool = True) -> Verdict:
    signals = keep_meaningful(found)
    signals = signals + find_combinations(signals)
    total = total_score(signals)
    level = level_for(total)
    for signal in signals:
        if signal.floor is not None and _ORDER[signal.floor] > _ORDER[level]:
            level = signal.floor
    if level is RiskLevel.NO_STRONG_SIGNS and not signals and not enough_text:
        level = RiskLevel.NOT_ENOUGH_INFO
    warned = level in (RiskLevel.HIGH, RiskLevel.SUSPICIOUS)
    ordered = tuple(sorted(signals, key=lambda s: -s.weight))
    return Verdict(level, pick_type(signals) if warned else None, total, ordered)
