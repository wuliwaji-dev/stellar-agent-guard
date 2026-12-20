# 🛡 Agent Guard — policy guardrails for AI-agent payments on Stellar

AI agents can now hold Stellar wallets and pay for APIs and services
(x402 / machine payments), but no owner should let an agent spend
unsupervised. **Agent Guard is the policy layer in front of the wallet:**
the agent proposes a payment, the guard checks owner-set rules, and only
approved payments are submitted to Stellar. Blocked payments never reach
the network — and every decision lands in a tamper-evident audit log.

## What it does

- **Per-transaction limit** and **rolling 24h daily limit** (XLM)
- **Destination allowlist** — agent can only pay approved providers
- **Human-approval threshold** — larger payments pause for the owner
- **Hash-chained audit log** — each decision entry hashes the previous
  one; tampering breaks the chain (`verify_audit_chain()`)
- **On-chain binding** — the audit-entry hash is written into the Stellar
  transaction memo (`guard:<hash-prefix>`), so any settled payment can be
  traced back to the exact policy decision that approved it

## Proof it runs on Stellar testnet

A real guard-approved payment settled on testnet (2026-12-20):

- **Tx hash:** `5b1a6f0639c7575bff1191169d53af0ffd804cb4bac5bdf549bcd33686bce924`
- **Explorer:** https://stellar.expert/explorer/testnet/tx/5b1a6f0639c7575bff1191169d53af0ffd804cb4bac5bdf549bcd33686bce924
- Ledger 6352076, 1.5 XLM, memo `guard:8eeab7514807e5823bfeb`
- Agent wallet `GABDV6CXHB3DVDQP7C7EQ3EAB7FGCYJMB22I2I5O4DFZTCYGDOCACAT4`
  → provider `GDYALJUJ7I2QCQ7DN653FXLTLZYDJY7H72XF7WA3OQ4MVOVBLGFEMHYH`
- In the same run, three proposals were **blocked** before touching the
  network: over approval threshold, non-allowlisted destination, over
  per-tx limit. Full record in [`proof.json`](proof.json).

## Run it

```bash
pip install -r requirements.txt

python3 -m unittest        # 6 policy tests, no network/keys needed
python3 guard.py           # offline demo: 1 approved, 3 blocked
python3 demo_testnet.py    # end-to-end: Friendbot-funded testnet
                           # accounts, guard decides, approved settles
python3 app.py             # web dashboard at http://localhost:8765
```

The web dashboard lets the owner edit policy and simulate agent payment
proposals. Set `AGENT_SECRET` (a **testnet** secret key) to settle
approved payments on testnet from the dashboard; without it, it runs in
dry-run decision mode.

## Architecture

| File | Role |
|---|---|
| `guard.py` | Pure policy + audit logic (stdlib only, fully unit-tested) |
| `stellar_pay.py` | Testnet submission layer (stellar-sdk, Friendbot) |
| `demo_testnet.py` | End-to-end proof run → `proof.json` |
| `app.py` | Owner dashboard (stdlib HTTP server) |
| `test_guard.py` | 6 unit tests |

The guard is deliberately network-free: policy decisions are deterministic
and testable, and the Stellar layer only ever sees approved payments.
The same guard can front mainnet by swapping the Horizon endpoint and
network passphrase — policy code does not change.

## Why Stellar

Stellar's low fees and fast finality make it the natural rail for
high-frequency agent micropayments; Agent Guard makes those payments
safe to delegate. Target users: anyone running an agent with a budget —
API buyers, data purchasers, autonomous services — who needs spending
caps, vendor allowlists, and an audit trail their accountant can verify.

## Roadmap

- Soroban policy contract so limits are enforced on-chain, not just client-side
- USDC / other asset policies with per-asset limits
- x402 middleware: drop-in guard for agent HTTP payment clients
- Owner notifications (Telegram/email) on blocked / approval-needed payments

## License

MIT
