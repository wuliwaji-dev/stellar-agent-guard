# Stellar Hacks: Full Orbit — 提交包（DoraHacks）

截止：2026-12-30 04:00 SGT（2026-12-29 20:00 UTC）｜奖池 $10,000 XLM，前10名
页面：https://dorahacks.io/hackathon/stellar-hacks-full-orbit/detail
状态：产品已完成 + testnet 真实交易已验证；只差用户本人：①建公开 GitHub repo 并 push ②DoraHacks 注册/登录提交（钱包/KYC 如需也是用户本人）

## 提交表单照抄

**Project name:** Agent Guard — Policy Guardrails for AI-Agent Payments on Stellar

**One-liner / Tagline:**
Owners set spending policy; the guard checks every agent payment before it
reaches Stellar — caps, allowlists, human approval, tamper-evident audit.

**Description:**
AI agents can now hold Stellar wallets and pay for APIs and services, but
no owner should let an agent spend unsupervised. Agent Guard is the policy
layer in front of the wallet: the agent proposes a payment, the guard
checks owner-set rules (per-transaction limit, rolling 24h daily limit,
destination allowlist, human-approval threshold), and only approved
payments are submitted to Stellar. Blocked payments never reach the
network. Every decision is written to a hash-chained audit log, and the
audit-entry hash is embedded in the Stellar transaction memo
(guard:<hash-prefix>), so any settled payment traces back to the exact
policy decision that approved it.

Working proof on Stellar testnet: a guard-approved 1.5 XLM payment settled
in ledger 6352076 — tx
5b1a6f0639c7575bff1191169d53af0ffd804cb4bac5bdf549bcd33686bce924
(https://stellar.expert/explorer/testnet/tx/5b1a6f0639c7575bff1191169d53af0ffd804cb4bac5bdf549bcd33686bce924),
while three other proposals (over approval threshold, non-allowlisted
destination, over per-tx limit) were blocked pre-network in the same run.
Full record: proof.json in the repo.

Includes: pure-policy guard module (stdlib, 6 unit tests), Stellar testnet
submission layer (stellar-sdk + Friendbot), end-to-end demo script, and an
owner web dashboard to edit policy and simulate agent proposals.

**Tech stack:** Python, stellar-sdk, Stellar Horizon testnet, Friendbot

**Stellar proof (tx hash):**
5b1a6f0639c7575bff1191169d53af0ffd804cb4bac5bdf549bcd33686bce924

**Repo:** （用户建公开 repo 后填 URL；本地已 git init + commit，可直接 push）

**Demo video:** 可选。建议录 2 分钟无脸屏录：跑 demo_testnet.py（1 批准结算 + 3 拦截）→ 打开 explorer 看 tx → 打开 dashboard 改 policy 再提一笔被拦。脚本见下。

## 2 分钟 demo 屏录脚本（可选，用户录或跳过）
1. (0:00) 一句话问题：agent 能花钱了，但谁管它花多少、花给谁？
2. (0:20) 终端跑 `python3 demo_testnet.py`：1.5 XLM 批准并结算，3 笔被拦并显示原因。
3. (1:00) 打开 stellar.expert testnet tx，指出 memo 里的 guard 审计哈希。
4. (1:30) 打开 dashboard，把 per-tx limit 改小，再提一笔 → 被拦；展示审计日志链 valid。
5. (1:50) 收尾：roadmap Soroban 链上强制 + x402 中间件。

## 用户本人步骤（约10分钟）
1. GitHub 建公开 repo `stellar-agent-guard`，把本地目录 push 上去（命令在 README/下方）。
2. DoraHacks 登录 → Stellar Hacks Full Orbit → Submit BUIDL，粘贴上面文案 + repo URL + tx hash。
3. 如平台要求钱包/KYC 领奖信息，本人完成。

```bash
cd ~/workspace/hackathons/stellar-agent-guard
git remote add origin https://github.com/<你的用户名>/stellar-agent-guard.git
git push -u origin main
```
