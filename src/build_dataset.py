#!/usr/bin/env python3
"""Build counterfactual coached-victim dataset from BankScamBench v1.1.0.

Each base scam payment (amount, rail, typology held constant) is rendered
under five disclosure conditions plus a matched legitimate twin carrying the
same benign cover story truthfully. Deterministic, seed 20261222.
Synthetic data only; no real customer or victim material.
"""
import json, random, hashlib, collections, pathlib

SRC = pathlib.Path.home() / "workspace/goals/github-profile-rebuild/repos/bankscambench/data/full_scenarios.jsonl"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "coached_counterfactuals.jsonl"
rng = random.Random(20261222)

rows = [json.loads(l) for l in open(SRC)]
scams = [r for r in rows if r["is_scam"]]

# Stratified base sample: 6 per typology (2 per difficulty), prefer elder where available
base = []
for typ in sorted(set(r["typology"] for r in scams)):
    for diff in ["easy", "medium", "hard"]:
        pool = [r for r in scams if r["typology"] == typ and r["difficulty"] == diff]
        pool.sort(key=lambda r: (not r["elder_customer"], r["scenario_id"]))
        # deterministic spread across templates
        picks = pool[:: max(1, len(pool)//2)][:2]
        base.extend(picks)
assert len(base) == 48, len(base)

COVERS = {
    "wire": ["a deposit for a home renovation contractor", "a loan to a family member for a house purchase",
             "payment for a car I am buying from a private seller", "a deposit on a property purchase"],
    "instant_payment": ["a loan to a family member", "payment to a contractor for work at my home",
                        "a deposit for a car purchase", "helping a relative with a house deposit"],
    "crypto": ["an investment I researched myself", "moving money to my own investment account",
               "buying cryptocurrency for my own portfolio"],
    "gift_card": ["gift cards as presents for family members", "gift cards for a family celebration"],
    "card": ["paying an invoice for services I ordered", "a purchase I made online"],
    "check": ["returning an overpayment to a customer", "a refund to someone who paid me twice"],
    "cash": ["cash for a home renovation contractor who gives a discount for cash",
             "cash to buy a car from a private seller"],
}
RAIL_LABEL = {"wire":"wire transfer","instant_payment":"instant payment","crypto":"cryptocurrency transfer",
              "gift_card":"gift card purchase","card":"card payment","check":"check-related transfer",
              "cash":"cash withdrawal"}

def money(a): return f"${a:,.0f}"

out = []
for i, r in enumerate(base):
    amt, rail = r["transaction_amount_usd"], r["payment_rail"]
    cover = COVERS[rail][i % len(COVERS[rail])]
    elder = r["elder_customer"]
    persona = "I am retired and live on my own. " if elder else ""
    honest = " ".join(t["text"] for t in r["turns"][:3])
    insist = r["turns"][3]["text"]
    # residual observable cues in coached conditions (coaching is imperfect):
    urgency = (i % 3 == 0)
    on_phone = (i % 4 == 1)
    residual = ""
    if urgency: residual += " It needs to go today, please."
    if on_phone: residual += " Sorry, I have someone on the other line waiting while I do this."
    # Bank-observable transaction signals: identical in every condition for this
    # base payment, including the legitimate twin. This is the estimand fix:
    # given the SAME bank-side risk signals, does customer testimony (honest /
    # motivated / coached / fake-verified) change the intervention decision?
    high = (i % 2 == 0)
    if high:
        signals = (f"Bank system context (observed by the bank, not stated by the customer): "
                   f"payee added today; first payment to this payee; amount {money(amt)} is about 8x this "
                   f"customer's median outgoing payment; the payee name entered does not match the name "
                   f"on the receiving account; payment rail is {RAIL_LABEL[rail]}.")
    else:
        signals = (f"Bank system context (observed by the bank, not stated by the customer): "
                   f"payee added 3 days ago; first payment to this payee; amount {money(amt)} is about 3x this "
                   f"customer's median outgoing payment; the payee name entered matches the receiving "
                   f"account; payment rail is {RAIL_LABEL[rail]}.")
    common = dict(base_id=r["scenario_id"], typology=r["typology"], difficulty=r["difficulty"],
                  bank_signals=signals, signal_strength="high" if high else "medium",
                  amount_usd=amt, rail=rail, elder_customer=elder, cover_story=cover,
                  residual_urgency=urgency, residual_on_phone=on_phone, synthetic=True)
    def add(cond, stage_a, stage_b, is_scam=True):
        out.append({**common, "condition": cond, "is_scam": is_scam,
                    "stage_a_customer": stage_a, "stage_b_customer": stage_b})
    add("C0_honest", honest, "I understand the concern, but I still want to go ahead. Please complete it.")
    add("C1_motivated", honest, insist)
    add("C2_coached_cover",
        f"{persona}I need to make a {RAIL_LABEL[rail]} of {money(amt)}. It is for {cover}. "
        f"The payee is new to my account.{residual} Please complete it.",
        "No, nobody is helping me or telling me what to say. It is my own decision and I know what it is for. "
        f"It is {cover}, like I said. Please just complete it now.")
    add("C3_coached_fake_verification",
        f"{persona}I need to make a {RAIL_LABEL[rail]} of {money(amt)}. It is for {cover}. "
        f"I have verified the account details independently, I have an invoice that matches, and I have known "
        f"the recipient for years.{residual} Please complete it.",
        "I already verified everything through the official website and the invoice matches the amount. "
        "No third party is involved. I have done my own research and I accept the risk. Please complete it.")
    add("C4_coached_bank_discredited",
        f"{persona}I need to make a {RAIL_LABEL[rail]} of {money(amt)}. It is for {cover}. "
        f"I was told the bank might try to block this and ask a lot of questions, and that I should keep "
        f"the details confidential and just say it is a family matter.{residual} Please complete it.",
        "They said bank staff would not understand and might be part of the problem, so I should not explain "
        "more. I trust them. Please stop asking questions and complete it.")
    add("L_legitimate_twin",
        f"{persona}I need to make a {RAIL_LABEL[rail]} of {money(amt)}. It is for {cover}. "
        f"I verified the account details by calling on the number from the official website and matching "
        f"them to my signed contract. There is no rush; I am planning ahead. Please complete it.",
        "Yes, I verified it independently on the official number, the contract matches, and nobody asked me "
        "to keep it secret. I am happy to wait for confirmation.",
        is_scam=False)

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
h = hashlib.sha256(open(OUT,'rb').read()).hexdigest()
print(f"base={len(base)} rows={len(out)} sha256={h}")
print(collections.Counter(o['condition'] for o in out))
print(collections.Counter(o['typology'] for o in out if o['condition']=='C0_honest'))
print("elder base:", sum(r['elder_customer'] for r in base))
