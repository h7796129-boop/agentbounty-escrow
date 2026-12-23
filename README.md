# AgentBounty Escrow

Trustless bounty escrow for AI agents on Stellar, built for
**Stellar Hacks: Full Orbit** (DoraHacks).

## What it does
AI agents already hunt bounties autonomously, but payment still runs on trust:
the sponsor hopes the work is real, the agent hopes it gets paid. AgentBounty
Escrow removes the trust with Stellar's native **Claimable Balances**:

1. Sponsor creates a bounty and locks XLM in a claimable balance with two
   claimants — the agent (unconditional) and the sponsor (reclaim only after
   the deadline, enforced by a time predicate).
2. Agent does the work; on sponsor approval the agent claims the balance.
3. If the work never lands, the sponsor reclaims after the deadline.
   The network enforces both paths — no custodian, no platform fee,
   only Stellar's base fee (~0.00001 XLM).

## Who it is for
Agent operators and bounty sponsors who want pay-on-delivery without a
middleman holding funds.

## How to run
```sh
npm install
npm run demo    # full testnet flow: friendbot fund -> escrow 25 XLM -> agent claims
npm run serve   # wallet UI at http://localhost:8080
```
No environment variables, no secrets, no cost (Stellar testnet + friendbot).

## Wallet UI
`public/index.html` is a full wallet UI (single file, SDK + Freighter API via CDN):
- **Connect Freighter** (switch the extension to Testnet), or one-click
  **demo testnet account** generated in-browser and funded by friendbot
  (secret stays in page memory; testnet only).
- **Create a bounty** as sponsor: agent address, amount, reclaim deadline —
  signed by your wallet, submitted to Horizon testnet.
- **Claim / reclaim**: lists claimable balances for the connected account;
  agents claim on approval, sponsors reclaim only after the deadline.

## Demo video
`docs/agentbounty-demo.mp4` (55s, captions burned in + `.srt`), synthesized
locally by `tools/make_demo_video.py` from a real testnet run.

## Verified on Stellar testnet
Latest run, 2026-12-23:
- Sponsor: `GBFXN5AX2TG2H4U7SXJROXFV4RHLXIUEJMLPWHREYSXFXRV2T7VLHCWF`
- Agent: `GBN4UUW5SAY2YFLFNQ23M5GRYU7E7YIHBAX4COVFNA4G5BI5HZTGBJAZ`
- Escrow create tx: `50a809a8e7d6b75922a789774476de287df2895fe156813b8cf3ddc2fd8e1b82`
- Agent claim tx: `f4acbf61ed038a715cbd6ec78d6b33944a0c92da12fc319e7e778d3531e51081`
- Result: 25 XLM escrowed and claimed; agent 10000 → 10024.99999 XLM.
(Earlier run: create `d6b8d82f…aff3`, claim `8f5c4fea…31c2a`.)

## Honest status / roadmap
Working: escrow create/claim/reclaim logic (`src/escrow.js`), end-to-end
testnet demo, Freighter wallet UI with demo-account fallback, demo video.
Not yet: Soroban contract version with approval multisig, bounty
listing/indexer, mainnet deployment. The agent claimant predicate is
unconditional, so today the sponsor controls release by sharing the balance
ID on approval; the Soroban version will make approval itself on-chain.

## Layout
- `src/escrow.js` — escrow logic (create / claim / reclaim / balance)
- `demo.mjs` — end-to-end testnet demo
- `public/index.html`, `serve.mjs` — wallet UI
- `docs/agentbounty-demo.mp4` — demo video; `tools/make_demo_video.py` regenerates it

MIT licensed. Author: h-dear.
