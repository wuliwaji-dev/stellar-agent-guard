"""Policy guard for AI-agent payments on Stellar.

The guard sits in front of a Stellar payment: an agent proposes a payment,
the guard checks it against owner-set policy, and only approved payments
are handed to the Stellar submission layer. This module is pure policy +
audit logic (stdlib only) so it can be tested without network or keys.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field


@dataclass
class Policy:
    per_tx_limit: float          # max XLM per single payment
    daily_limit: float           # max XLM per rolling 24h
    allowlist: set[str] = field(default_factory=set)   # approved destinations
    approval_threshold: float = float("inf")           # above this, human must approve


@dataclass
class Decision:
    approved: bool
    reason: str
    needs_human_approval: bool = False


class AgentGuard:
    def __init__(self, policy: Policy):
        self.policy = policy
        self._history: list[dict] = []   # approved payments {ts, dest, amount}
        self._audit: list[dict] = []     # hash-chained decision log

    def _spent_last_24h(self, now: float) -> float:
        return sum(p["amount"] for p in self._history if now - p["ts"] < 86400)

    def check(self, destination: str, amount: float, now: float | None = None) -> Decision:
        now = time.time() if now is None else now
        if amount <= 0:
            decision = Decision(False, "amount must be positive")
        elif self.policy.allowlist and destination not in self.policy.allowlist:
            decision = Decision(False, "destination not on allowlist")
        elif amount > self.policy.per_tx_limit:
            decision = Decision(False, f"exceeds per-transaction limit {self.policy.per_tx_limit} XLM")
        elif self._spent_last_24h(now) + amount > self.policy.daily_limit:
            decision = Decision(False, f"exceeds daily limit {self.policy.daily_limit} XLM")
        elif amount > self.policy.approval_threshold:
            decision = Decision(False, "above approval threshold", needs_human_approval=True)
        else:
            decision = Decision(True, "within policy")
        self._log(now, destination, amount, decision)
        if decision.approved:
            self._history.append({"ts": now, "dest": destination, "amount": amount})
        return decision

    def _log(self, ts: float, dest: str, amount: float, decision: Decision) -> None:
        prev = self._audit[-1]["hash"] if self._audit else "genesis"
        entry = {"ts": ts, "dest": dest, "amount": amount,
                 "approved": decision.approved, "reason": decision.reason, "prev": prev}
        entry["hash"] = hashlib.sha256(
            json.dumps(entry, sort_keys=True).encode()).hexdigest()
        self._audit.append(entry)

    def audit_log(self) -> list[dict]:
        return list(self._audit)

    def verify_audit_chain(self) -> bool:
        prev = "genesis"
        for entry in self._audit:
            body = {k: v for k, v in entry.items() if k != "hash"}
            if entry["prev"] != prev:
                return False
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != entry["hash"]:
                return False
            prev = entry["hash"]
        return True


if __name__ == "__main__":
    guard = AgentGuard(Policy(per_tx_limit=5, daily_limit=12,
                              allowlist={"GDEST_API_PROVIDER"},
                              approval_threshold=3))
    for dest, amt in [("GDEST_API_PROVIDER", 1.5), ("GDEST_API_PROVIDER", 4),
                      ("GSTRANGER", 1), ("GDEST_API_PROVIDER", 9)]:
        d = guard.check(dest, amt)
        print(f"{amt} XLM -> {dest}: {'APPROVED' if d.approved else 'BLOCKED'} ({d.reason})")
    print("audit chain valid:", guard.verify_audit_chain())
