#!/usr/bin/env python3
"""Synthesize the AgentBounty Escrow demo video locally (PIL frames + ffmpeg).

No screen recording, no cost. Terminal lines are from a real testnet run
(2026-12-23): create tx 50a809a8..., claim tx f4acbf61...
Output: docs/agentbounty-demo.mp4 (1280x720) + docs/agentbounty-demo.srt
"""
import os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (11, 16, 32); CARD = (18, 25, 53); LINE = (38, 48, 92)
FG = (232, 236, 248); MUT = (170, 180, 212); ACC = (91, 124, 255)
OK = (126, 226, 168); WARN = (255, 212, 121)
FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size): return ImageFont.truetype(FD + name, size)
F_TITLE = font("DejaVuSans-Bold.ttf", 64)
F_H = font("DejaVuSans-Bold.ttf", 40)
F_B = font("DejaVuSans.ttf", 30)
F_S = font("DejaVuSans.ttf", 24)
F_MONO = font("DejaVuSansMono.ttf", 25)
F_MONO_S = font("DejaVuSansMono.ttf", 21)
F_CAP = font("DejaVuSans-Bold.ttf", 30)

ROOT = os.path.join(os.path.dirname(__file__), "..")
FRAMES = "/tmp/dora-video-frames"
os.makedirs(FRAMES, exist_ok=True)
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)

segments = []  # (image, seconds, caption)
def base():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 8], fill=ACC)
    return img, d

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def caption(d, text):
    lines = wrap(d, text, F_CAP, W - 160)
    y = H - 34 - 40 * len(lines)
    d.rounded_rectangle([60, y - 14, W - 60, H - 22], 14, fill=(6, 9, 22))
    for ln in lines:
        d.text(((W - d.textlength(ln, font=F_CAP)) / 2, y), ln, font=F_CAP, fill=WARN)
        y += 40

def card(d, x, y, w, h, title, body, title_color=FG):
    d.rounded_rectangle([x, y, x + w, y + h], 16, fill=CARD, outline=LINE, width=2)
    d.text((x + 26, y + 20), title, font=F_H, fill=title_color)
    yy = y + 84
    for ln in wrap(d, body, F_S, w - 52):
        d.text((x + 26, yy), ln, font=F_S, fill=MUT); yy += 34

# 1 title
img, d = base()
d.text((90, 190), "AgentBounty Escrow", font=F_TITLE, fill=FG)
d.text((92, 285), "Trustless bounty escrow for AI agents on Stellar", font=F_B, fill=MUT)
d.rounded_rectangle([90, 360, 560, 420], 30, fill=(29, 42, 94))
d.text((120, 374), "Stellar Hacks: Full Orbit", font=F_S, fill=FG)
d.text((92, 470), "Native Claimable Balances · no custodian · no platform fee", font=F_S, fill=OK)
segments.append((img, 4.5, "AgentBounty Escrow — trustless bounty payments for AI agents, on Stellar."))

# 2 problem
img, d = base()
d.text((90, 80), "The problem: payment runs on trust", font=F_H, fill=FG)
card(d, 90, 190, 500, 240, "Sponsor", "hopes the agent's work is real before paying")
card(d, 690, 190, 500, 240, "AI agent", "hopes the sponsor actually pays after delivery")
d.text((618, 285), "?", font=F_TITLE, fill=WARN)
segments.append((img, 5.5, "Agents already hunt bounties autonomously — but getting paid still runs on trust."))

# 3 how it works, steps appear one by one
steps = [
    ("1 · Lock", "Sponsor locks XLM in a Claimable Balance: agent claimant + sponsor reclaim after deadline."),
    ("2 · Work & approve", "Agent delivers; sponsor approves and shares the balance ID."),
    ("3 · Claim or reclaim", "Agent claims on approval. No delivery? Sponsor reclaims after the deadline. The network enforces both."),
]
for i in range(3):
    img, d = base()
    d.text((90, 70), "How it works", font=F_H, fill=FG)
    for j in range(i + 1):
        card(d, 90, 160 + j * 150, 1100, 132, steps[j][0], steps[j][1],
             title_color=OK if j == i else FG)
    caps = ["The sponsor locks XLM in a native Claimable Balance.",
            "The agent works; on approval the sponsor releases the balance ID.",
            "Claim on approval — or reclaim after the deadline. Enforced by Stellar itself."]
    segments.append((img, 4.0, caps[i]))

# 4 terminal: real run, lines reveal
term_lines = [
    ("$ npm run demo", FG),
    ("sponsor GBFXN5AX…VLHCWF", MUT),
    ("agent   GBN4UUW5…HZTGBJAZ", MUT),
    ("funded via friendbot; agent balance before: 10000.0000000", FG),
    ("escrow created, balanceId: 00000000030c4068…75e90a0", OK),
    ("create tx: 50a809a8e7d6b759…fd8e1b82", OK),
    ("claim tx:  f4acbf61ed038a71…e51081", OK),
    ("agent balance after: 10024.9999900", FG),
]
term_caps = [
    "Real run on Stellar testnet — fresh accounts, funded by friendbot, zero cost.",
    "25 XLM is locked in escrow. The create transaction is on-chain.",
    "The agent claims. Balance: 10,000 → 10,024.99999 XLM. Only the base fee is lost.",
]
for stage, upto in enumerate([4, 6, 8]):
    img, d = base()
    d.text((90, 56), "Live on testnet", font=F_H, fill=FG)
    d.rounded_rectangle([90, 140, 1190, 560], 16, fill=(6, 9, 22), outline=LINE, width=2)
    for r, g, b in [(255, 95, 86), (255, 189, 46), (39, 201, 63)]:
        pass
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([120 + i * 34, 162, 142 + i * 34, 184], fill=c)
    y = 215
    for text, color in term_lines[:upto]:
        d.text((125, y), text, font=F_MONO, fill=color); y += 42
    segments.append((img, 5.0, term_caps[stage]))

# 5 wallet UI
ui_steps = [
    ("Connect Freighter", "or spin up a demo testnet account in the browser"),
    ("Create a bounty", "agent address, amount, reclaim deadline — sign once"),
    ("Claim", "agents claim approved bounties; sponsors reclaim after deadline"),
]
for i in range(3):
    img, d = base()
    d.text((90, 60), "Wallet UI", font=F_H, fill=FG)
    for j, (t, b) in enumerate(ui_steps):
        y = 150 + j * 140
        hl = j == i
        d.rounded_rectangle([90, y, 1190, y + 118], 16,
                            fill=(29, 42, 94) if hl else CARD,
                            outline=ACC if hl else LINE, width=3 if hl else 2)
        d.text((125, y + 18), f"{j+1} · {t}", font=F_H, fill=FG)
        d.text((127, y + 72), b, font=F_S, fill=MUT)
    caps = ["Connect Freighter — or use a one-click demo testnet account.",
            "Sponsors create escrows from the browser and sign with their wallet.",
            "Agents claim from the same page. No custodian anywhere."]
    segments.append((img, 4.0, caps[i]))

# 6 closing
img, d = base()
d.text((90, 90), "Verified. Open source. Zero cost to try.", font=F_H, fill=FG)
lines = [
    "Escrow tx   50a809a8e7d6b75922a789774476de287df2895fe156813b8cf3ddc2fd8e1b82",
    "Claim tx    f4acbf61ed038a715cbd6ec78d6b33944a0c92da12fc319e7e778d3531e51081",
    "",
    "github.com/h7796129-boop/agentbounty-escrow",
    "npm install && npm run demo",
    "",
    "AgentBounty Escrow — by h-dear",
]
y = 190
for ln in lines:
    d.text((92, y), ln, font=F_MONO_S, fill=OK if "tx" in ln else FG); y += 44
segments.append((img, 6.0, "Verified on testnet, open source, zero cost to try. AgentBounty Escrow."))

# render
concat, srt, t = [], [], 0.0
def ts(sec):
    ms = int(round(sec * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
for i, (img, dur, cap) in enumerate(segments):
    d = ImageDraw.Draw(img); caption(d, cap)
    p = os.path.join(FRAMES, f"f{i:02d}.png"); img.save(p)
    concat.append(f"file '{p}'\nduration {dur}")
    srt.append(f"{i+1}\n{ts(t)} --> {ts(t+dur)}\n{cap}\n")
    t += dur
concat.append(f"file '{os.path.join(FRAMES, f'f{len(segments)-1:02d}.png')}'")
open("/tmp/dora-concat.txt", "w").write("\n".join(concat))
open(os.path.join(ROOT, "docs/agentbounty-demo.srt"), "w").write("\n".join(srt))
out = os.path.join(ROOT, "docs/agentbounty-demo.mp4")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/dora-concat.txt",
                "-t", str(t),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-movflags", "+faststart", out],
               check=True, capture_output=True)
print("wrote", out, "duration", t, "s size", os.path.getsize(out))
