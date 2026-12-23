// End-to-end testnet demo: fund -> escrow -> claim. Zero cost (testnet).
import * as Stellar from "@stellar/stellar-sdk";
import { fundTestnetAccount, createBounty, claimBounty, balanceOf } from "./src/escrow.js";

const sponsor = Stellar.Keypair.random();
const agent = Stellar.Keypair.random();
console.log("sponsor", sponsor.publicKey());
console.log("agent  ", agent.publicKey());
await fundTestnetAccount(sponsor.publicKey());
await fundTestnetAccount(agent.publicKey());
console.log("funded via friendbot; agent balance before:", await balanceOf(agent.publicKey()));

const deadline = Math.floor(Date.now() / 1000) + 7 * 24 * 3600;
const { balanceId, txHash } = await createBounty({
  sponsor, agentPublicKey: agent.publicKey(), amountXlm: "25",
  deadlineUnix: deadline, title: "fix-flaky-test",
});
console.log("escrow created, balanceId:", balanceId);
console.log("create tx:", txHash);

const claim = await claimBounty({ agent, balanceId });
console.log("claim tx:", claim.txHash);
console.log("agent balance after:", await balanceOf(agent.publicKey()));
console.log(JSON.stringify({ sponsor: sponsor.publicKey(), agent: agent.publicKey(), balanceId, createTx: txHash, claimTx: claim.txHash }, null, 2));
