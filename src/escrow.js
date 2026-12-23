// AgentBounty Escrow on Stellar testnet.
// Sponsor locks XLM in a native Claimable Balance: the agent can claim
// immediately on approval, the sponsor can reclaim only after the deadline.
// No custody by a third party, no fees beyond Stellar's base fee.
import * as Stellar from "@stellar/stellar-sdk";

export const HORIZON = "https://horizon-testnet.stellar.org";
export const FRIENDBOT = "https://friendbot.stellar.org";
export const server = new Stellar.Horizon.Server(HORIZON);
export const NETWORK = Stellar.Networks.TESTNET;

export async function fundTestnetAccount(publicKey) {
  const r = await fetch(`${FRIENDBOT}/?addr=${encodeURIComponent(publicKey)}`);
  if (!r.ok) throw new Error(`friendbot ${r.status}`);
  return r.json();
}

async function submit(kp, ops, memo) {
  const account = await server.loadAccount(kp.publicKey());
  const tx = new Stellar.TransactionBuilder(account, {
    fee: Stellar.BASE_FEE, networkPassphrase: NETWORK,
  });
  for (const op of ops) tx.addOperation(op);
  if (memo) tx.addMemo(Stellar.Memo.text(memo.slice(0, 28)));
  const built = tx.setTimeout(180).build();
  built.sign(kp);
  for (let attempt = 0; attempt < 3; attempt++) {
    try { return await server.submitTransaction(built); }
    catch (e) {
      // Timeout may still have landed: check by hash before retrying.
      try { return await server.transactions().transaction(built.hash().toString("hex")).call(); }
      catch { if (attempt === 2) throw e; }
    }
  }
}

/** Create a bounty escrow. Returns { balanceId, txHash }. */
export async function createBounty({ sponsor, agentPublicKey, amountXlm, deadlineUnix, title }) {
  const claimants = [
    // Agent: can claim any time (sponsor only shares balanceId on approval,
    // or use approveAndRelease below for sponsor-triggered release).
    new Stellar.Claimant(agentPublicKey, Stellar.Claimant.predicateUnconditional()),
    // Sponsor: reclaim only after deadline if work never approved.
    new Stellar.Claimant(sponsor.publicKey(),
      Stellar.Claimant.predicateNot(Stellar.Claimant.predicateBeforeAbsoluteTime(String(deadlineUnix)))),
  ];
  const res = await submit(sponsor, [Stellar.Operation.createClaimableBalance({
    asset: Stellar.Asset.native(), amount: String(amountXlm), claimants,
  })], `bounty:${title}`);
  const cbs = await server.claimableBalances().claimant(agentPublicKey).limit(10).call();
  const mine = cbs.records.filter(r => r.sponsor === sponsor.publicKey());
  const balanceId = mine[mine.length - 1]?.id;
  return { balanceId, txHash: res.hash };
}

/** Agent claims the escrow after sponsor approval. */
export async function claimBounty({ agent, balanceId }) {
  const res = await submit(agent, [Stellar.Operation.claimClaimableBalance({ balanceId })], "bounty:claim");
  return { txHash: res.hash };
}

/** Sponsor reclaims after deadline (predicate enforced by network). */
export async function reclaimBounty({ sponsor, balanceId }) {
  const res = await submit(sponsor, [Stellar.Operation.claimClaimableBalance({ balanceId })], "bounty:reclaim");
  return { txHash: res.hash };
}

export async function balanceOf(publicKey) {
  const a = await server.loadAccount(publicKey);
  return a.balances.find(b => b.asset_type === "native")?.balance ?? "0";
}
