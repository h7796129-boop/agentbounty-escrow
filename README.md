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
npm run serve   # static demo page at http://localhost:8080
```
No environment variables, no secrets, no cost (Stellar testnet + friendbot).

## Verified on Stellar testnet
- Sponsor: `GDH3RNCGDQAG3OCEA4MPEBL3RYDPJWSSMGB7LIUFVFBE3FJISL4U2G23`
- Agent: `GBNSJHRGSYLY4BBARI4DYLZEWTSAHRSCNQJFDJPZUN4LTOR3KYFOP65V`
- Escrow create tx: `d6b8d82f4c18da77fd57b821641127c000b14bf6d5387a5c546b67befb64aff3`
- Agent claim tx: `8f5c4fea140d1a56a3fe27c6490e79fc05f4d2fd3c3dd23b98e4dbbc6d231c2a`
- Result: 25 XLM escrowed and claimed; agent 10000 → 10024.99999 XLM.

## Honest status / roadmap
Working: escrow create/claim/reclaim logic (`src/escrow.js`), end-to-end
testnet demo, static demo page. Not yet: wallet-connect UI (Freighter),
Soroban contract version with approval multisig, bounty listing/indexer,
mainnet deployment. The agent claimant predicate is unconditional, so today
the sponsor controls release by sharing the balance ID on approval; the
Soroban version will make approval itself on-chain.

## Layout
- `src/escrow.js` — escrow logic (create / claim / reclaim / balance)
- `demo.mjs` — end-to-end testnet demo
- `public/index.html`, `serve.mjs` — demo page

MIT licensed. Author: h-dear.
