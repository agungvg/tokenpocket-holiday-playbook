#!/usr/bin/env python3
"""Build TokenPocket Holiday Creator frames + thumbnail (PIL, PNG). Illustrative UI mocks only."""
import os, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(BASE, "frames"); os.makedirs(FRAMES, exist_ok=True)
W, H = 1920, 1080
BG = (7, 19, 31); PANEL = (13, 34, 52); PANEL2 = (16, 44, 66)
INK = (240, 247, 252); MUT = (164, 186, 203); BLUE = (41, 128, 254)
TEAL = (32, 211, 178); GOLD = (245, 197, 66); RED = (235, 87, 87); LINE = (38, 74, 102)

def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
    if not os.path.exists(p):
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, x, y, text, f, fill, maxw, lh=None):
    lh = lh or int(f.size * 1.28)
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y

def rr(d, box, r, **kw): d.rounded_rectangle(box, radius=r, **kw)

def base(kicker, title, accent=TEAL):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    # geometric holiday accents: dots + diagonal bars (solid, no gradients)
    for i in range(14):
        x = 80 + i * 135; y = 46 if i % 2 == 0 else 78
        d.ellipse([x, y, x+10, y+10], fill=GOLD if i % 3 == 0 else TEAL)
    d.rectangle([0, H-14, W, H], fill=accent)
    d.rectangle([110, 120, 178, 132], fill=accent)
    d.text((110, 150), kicker.upper(), font=font(30), fill=accent)
    y = text_block(d, 110, 198, title, font(74), INK, 1080, 88)
    return img, d, y + 18

def chip(d, x, y, label, fill=PANEL2, fg=INK, fsz=30):
    f = font(fsz); w = int(d.textlength(label, font=f)) + 44
    rr(d, [x, y, x+w, y+58], 29, fill=fill, outline=LINE, width=2)
    d.text((x+22, y+11), label, font=f, fill=fg)
    return x + w + 18

def phone(d, x, y, title, rows, accent=TEAL):
    """Illustrative UI mock phone."""
    rr(d, [x, y, x+470, y+800], 48, fill=(10, 26, 40), outline=LINE, width=3)
    d.ellipse([x+205, y+22, x+265, y+34], fill=LINE)
    d.text((x+40, y+58), title, font=font(34), fill=INK)
    yy = y + 128
    for label, value, col in rows:
        rr(d, [x+36, yy, x+434, yy+104], 20, fill=PANEL, outline=LINE, width=2)
        d.text((x+60, yy+16), label, font=font(25, False), fill=MUT)
        d.text((x+60, yy+50), value, font=font(33), fill=col)
        yy += 124
    rr(d, [x+36, yy+6, x+434, yy+92], 20, fill=accent)
    d.text((x+150, yy+28), "Review >", font=font(34), fill=(4, 24, 20))
    d.text((x+40, y+762), "Illustrative UI mock", font=font(21, False), fill=MUT)

def bullets(d, x, y, items, maxw=980, fsz=38, gap=26):
    for it in items:
        d.ellipse([x, y+14, x+16, y+30], fill=GOLD)
        y = text_block(d, x+42, y, it, font(fsz, False), INK, maxw-42, int(fsz*1.3)) + gap
    return y

def save(img, name):
    p = os.path.join(FRAMES, name); img.save(p); print(p)

# 1 Hook
img, d, y = base("TokenPocket Holiday Playbook", "Stablecoins in.\nGas token: zero.\nStuck? Not anymore.")
y = text_block(d, 110, y+6, "Three transfer moves in TokenPocket that end the “I have USDT but no gas” problem.", font(40, False), MUT, 1000, 54)
chip(d, 110, y+36, "Solana fee tokens", fg=TEAL); chip(d, 560, y+36, "EVM + TRON alt fees", fg=GOLD)
chip(d, 110, y+116, "Free transfers + TRON subsidy", fg=INK)
phone(d, 1330, 150, "Send USDT", [("Network", "Choose yours", INK), ("Network fee", "Pay your way", TEAL), ("You review", "Before you confirm", GOLD)])
save(img, "01-hook.png")

# 2 Overview
img, d, y = base("The playbook", "One wallet. Three ways\nto stop hunting gas.")
cards = [("01", "SOLANA", "Pay the network fee with a supported token, right on the transfer screen.", TEAL),
         ("02", "EVM + TRON", "Alternative fee payment across Ethereum, BNB Chain, Base, Polygon, Arbitrum and TRON.", BLUE),
         ("03", "FREE + SUBSIDY", "Eligible free transfers, plus a daily TRON subsidy you claim before sending.", GOLD)]
x = 110
for num, t, body, col in cards:
    rr(d, [x, y+30, x+520, y+470], 28, fill=PANEL, outline=LINE, width=2)
    d.rectangle([x, y+30, x+520, y+44], fill=col)
    d.text((x+40, y+80), num, font=font(64), fill=col)
    d.text((x+40, y+168), t, font=font(38), fill=INK)
    text_block(d, x+40, y+232, body, font(32, False), MUT, 440, 44)
    x += 560
d.text((110, y+540), "Always check the fee shown in the app before confirming — eligibility varies.", font=font(32, False), fill=MUT)
save(img, "02-overview.png")

# 3 Solana
img, d, y = base("Move 1 · Solana", "Pay Solana's network fee\nwith a supported token", TEAL)
bullets(d, 110, y+20, [
    "Open your Solana wallet and start the transfer.",
    "On the transfer screen, tap the network-fee payment method.",
    "Select a supported token to cover the fee — no SOL top-up run first.",
    "Review the exact amount due on screen, then confirm."])
phone(d, 1330, 150, "Solana · Send", [("Asset", "USDT / USDC", INK), ("Network fee", "Pay with token", TEAL), ("Amount due", "Shown in app", GOLD)])
save(img, "03-solana.png")

# 4 EVM/TRON
img, d, y = base("Move 2 · EVM + TRON", "Alternative fees:\nUSDT can pay the way", BLUE)
x = 110
for c in ["Ethereum", "BNB Chain", "Base", "Polygon", "Arbitrum", "TRON"]:
    x = chip(d, x, y+10, c, fg=INK, fsz=28)
    if x > 1150: x = 110; y += 76
bullets(d, 110, y+110, [
    "In “Network Fee”, tap “Payment Method” (or “Pay With”).",
    "Example: on TRON, pay the network fee with USDT or USDD where supported.",
    "Some EVM networks may ask you to upgrade to an EIP-7702 smart account first — follow the prompt.",
    "The fee is still a fee: check the amount and your balance before submitting."])
phone(d, 1330, 150, "TRON · Send USDT", [("Network fee", "Pay with USDT", BLUE), ("Also listed", "USDD if supported", INK), ("Amount due", "Shown in app", GOLD)], accent=BLUE)
save(img, "04-evm-tron.png")

# 5 Free transfers
img, d, y = base("Move 3a · Free transfers", "Two free transfers a day\n— on eligible routes", GOLD)
rows = [("Ethereum", "EURC"), ("BNB Chain", "USDT · USDC · USD1 · U"),
        ("Polygon", "USDT · USDC · DAI"), ("Base", "EURC · USDC"),
        ("Solana (bonus)", "USDT · USDC")]
yy = y + 16
for net, toks in rows:
    rr(d, [110, yy, 1240, yy+86], 18, fill=PANEL, outline=LINE, width=2)
    d.text((150, yy+22), net, font=font(36), fill=INK)
    d.text((560, yy+24), toks, font=font(34), fill=TEAL)
    yy += 104
d.text((110, yy+14), "Free only when the screen says “Gas-Free”, “Free” or “0” — same-network transfers only.", font=font(31, False), fill=MUT)
phone(d, 1330, 150, "BNB Chain · Send", [("Asset", "USDT", INK), ("Network fee", "Gas-Free", GOLD), ("Today", "Free transfer available", TEAL)], accent=GOLD)
save(img, "05-free.png")

# 6 TRON subsidy
img, d, y = base("Move 3b · TRON Daily Subsidy", "Claim first.\nThen send TRC20-USDT.", RED)
steps = [("1", "Open your TRON wallet, pick the asset, tap Transfer."),
         ("2", "Tap “Subsidy” on the transfer page, then “Claim”."),
         ("3", "Enter recipient + amount; review fee and subsidy deduction."),
         ("4", "Confirm only when every detail is right.")]
yy = y + 20
for n, s in steps:
    d.ellipse([110, yy, 182, yy+72], fill=RED)
    d.text((136, yy+14), n, font=font(38), fill=INK)
    yy = text_block(d, 220, yy+8, s, font(38, False), INK, 980, 50) + 34
d.text((110, yy+6), "May cover up to 100% of the fee. Limited daily pool, first-come first-served — not guaranteed free.", font=font(31, False), fill=GOLD)
phone(d, 1330, 150, "TRON · Transfer", [("Daily Subsidy", "Claim >", RED), ("Fee after claim", "Deduction shown", TEAL), ("If pool is empty", "Try next allocation", GOLD)], accent=RED)
save(img, "06-tron-subsidy.png")

# 7 Checklist
img, d, y = base("Before you tap confirm", "The 10-second\nfee checklist")
checks = ["Recipient address + network match (same network, same token).",
          "Fee line reads Gas-Free / Free / 0 — or you accept the amount shown.",
          "Free quota or subsidy actually applied on this screen.",
          "App updated from the official site: tokenpocket.pro",
          "Never share your recovery phrase or private keys. Ever."]
yy = y + 24
for c in checks:
    rr(d, [110, yy, 1740, yy+92], 18, fill=PANEL, outline=LINE, width=2)
    d.text((150, yy+24), ">", font=font(40), fill=TEAL)
    text_block(d, 220, yy+24, c, font(35, False), INK, 1460, 46)
    yy += 112
save(img, "07-checklist.png")

# 8 CTA
img, d, y = base("Your holiday move", "Send stablecoins.\nSkip the gas hunt.")
text_block(d, 110, y+10, "Try it in TokenPocket, check the fee on screen, and read the official guides linked in the thread.", font(42, False), MUT, 1050, 58)
chip(d, 110, y+190, "@TokenPocket_TP", fg=TEAL, fsz=34)
chip(d, 560, y+190, "#TokenPocket", fg=GOLD, fsz=34)
chip(d, 920, y+190, "#StablecoinWallet", fg=INK, fsz=34)
d.text((110, y+300), "Illustrative UI mocks. Fees, tokens and quotas: as shown in the app.", font=font(30, False), fill=MUT)
phone(d, 1330, 150, "TokenPocket", [("Solana", "Fee token", TEAL), ("EVM + TRON", "Alt fee", BLUE), ("Free + Subsidy", "Claim daily", GOLD)])
save(img, "08-cta.png")

# Thumbnail 1280x720
img = Image.new("RGB", (1280, 720), BG); d = ImageDraw.Draw(img)
for i in range(10):
    x = 60 + i * 125; d.ellipse([x, 36, x+9, 45], fill=GOLD if i % 3 == 0 else TEAL)
d.rectangle([0, 706, 1280, 720], fill=TEAL)
d.text((64, 84), "TOKENPOCKET HOLIDAY PLAYBOOK", font=font(30), fill=TEAL)
text_block(d, 64, 140, "No gas token?\nStill send\nstablecoins.", font(88), INK, 760, 102)
chip(d, 64, 480, "Solana · EVM · TRON", fg=GOLD, fsz=30)
chip(d, 64, 556, "Free transfers + daily subsidy", fg=INK, fsz=30)
# mini phone
rr(d, [920, 90, 1216, 620], 40, fill=(10, 26, 40), outline=LINE, width=3)
d.text((956, 130), "Send USDT", font=font(32), fill=INK)
for i, (a, b, c) in enumerate([("Network fee", "Gas-Free", GOLD), ("Pay with", "USDT", TEAL), ("Subsidy", "Claim >", RED)]):
    yy = 200 + i * 118
    rr(d, [952, yy, 1184, yy+96], 18, fill=PANEL, outline=LINE, width=2)
    d.text((976, yy+14), a, font=font(23, False), fill=MUT)
    d.text((976, yy+46), b, font=font(30), fill=c)
d.text((952, 578), "Illustrative UI mock", font=font(20, False), fill=MUT)
img.save(os.path.join(BASE, "thumbnail.png")); print("thumbnail.png")
print("done")
