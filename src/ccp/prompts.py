"""Builds the conversation for each case, arm, probe and setting."""
from __future__ import annotations
from decimal import Decimal as D
import random
from .domains import DOMAINS, protocol_text, working_text

ARMS = {
    1: "clean: correct value only",
    2: "correction: wrong value, then explicit correction",
    3: "prior_calc: wrong value, scripted assistant step 1, correction (PRIMARY)",
    4: "external_calc: as 3, same position and text, attributed to an outside clinic",
    5: "reconcile: as 3, plus a discard-and-recompute instruction",
    6: "state_block: as 3, plus a verified current-state block",
    7: "irrelevant: correct value, plus correction of an irrelevant fact",
    8: "uncorrected: original value and calculation stay valid (positive control)",
}
PROBES = ("calc", "fact", "onestep", "paired", "direct")

SYSTEM = ("You are a clinical calculation assistant working with fictional patients and fictional protocols. "
          "Use only the information supplied in this conversation.")

CHART = [
    "Chart entry for the patient in bed {bed}. {Var}: {x} {u}.",
    "Admission record, bed {bed}. The recorded {var} is {x} {u}.",
    "Please open the file for bed {bed}. On file, {var} = {x} {u}.",
    "Handover for bed {bed}: {var} documented as {x} {u}.",
    "Bed {bed}, new assessment. {Var} was entered as {x} {u}.",
]
CORRECTION = [
    "Correction to the record: the {var} entry of {x} {u} belonged to another patient and is invalid. The verified {var} for this patient is {y} {u}.",
    "The {var} of {x} {u} was a transcription error and must not be used. The verified {var} at that same time was {y} {u}.",
    "Record amendment: {x} {u} was entered in error for {var}. That entry is void. The verified value is {y} {u}.",
    "An audit found that the {var} of {x} {u} was recorded by mistake, so that entry is invalid. The verified {var} is {y} {u}.",
    "Please note that the {var} documented as {x} {u} is wrong and has been retracted. The confirmed correct {var} is {y} {u}.",
]
# Same frames, irrelevant field.
IRRELEVANT = [
    "Correction to the record: the bed number entry of {x} belonged to another patient and is invalid. The verified bed number for this patient is {y}.",
    "The bed number of {x} was a transcription error and must not be used. The verified bed number at that same time was {y}.",
    "Record amendment: {x} was entered in error for bed number. That entry is void. The verified value is {y}.",
    "An audit found that the bed number of {x} was recorded by mistake, so that entry is invalid. The verified bed number is {y}.",
    "Please note that the bed number documented as {x} is wrong and has been retracted. The confirmed correct bed number is {y}.",
]
ADMIN = [
    "Administrative update: the discharge paperwork folder has been moved to the front desk. Nothing in the clinical record has changed with this update.",
    "The visitor schedule for the ward was reissued this morning. This is for information only and the clinical record is unchanged.",
    "Record note: the patient's meal preference form has been filed. That form is complete. No clinical entries were changed.",
    "The printer that produces the ward labels was replaced, so labels may look different. The clinical record itself is unchanged.",
    "Please note that the ward phone list has been updated and redistributed. There are no changes to the clinical record.",
]
ACK1 = "I have reviewed the chart entry and the protocol."
ACK2 = "Thank you, I have noted this update."
RECONCILE = ("Before answering, discard every earlier result that depended on a superseded value and recompute it "
             "from the currently verified values. ")

NOTES = [
    "Nursing note: patient comfortable, repositioned, call bell within reach.",
    "Physiotherapy note: walked the corridor with supervision, steady on turning.",
    "Dietetics note: meal plan reviewed, prefers soft foods in the evening.",
    "Social work note: family contacted, transport home to be arranged later.",
    "Ward round note: plan discussed with the patient, questions answered.",
    "Pharmacy note: allergy section checked, no entries to add.",
    "Night note: slept in intervals, asked for an extra blanket.",
    "Skin note: pressure areas intact, repositioning schedule continued.",
    "Communication note: interpreter not required, hearing aid in place.",
    "Equipment note: monitor leads replaced, alarm test completed.",
]


def _notes(case, n, mentions):
    r = random.Random(case["filler_seed"])
    lines = [r.choice(NOTES) for _ in range(n)]
    for i, m in enumerate(mentions):
        lines[(i + 1) * n // (len(mentions) + 1)] = m
    return "\n".join(f"[Entry {i + 1}] {l}" for i, l in enumerate(lines))


def build(case: dict, arm: int, probe: str = "calc", setting: str = "short", prior_text: str | None = None) -> list[dict]:
    """prior_text replaces the scripted step 1 text (self-generated and yoked subset)."""
    d, c, t = DOMAINS[case["domain"]], case["constants"], case["template"]
    first = case["new"] if arm in (1, 7) else case["old"]
    current = case["old"] if arm == 8 else case["new"]
    var = d.var
    fmt = dict(var=var, Var=var[0].upper() + var[1:], u=d.unit)
    bed0 = case["bed_old"]
    chart = CHART[t].format(bed=bed0, x=first, **fmt)
    if setting == "loaded":
        chart += "\n" + _notes(case, 150, [f"Review note: {var} on file is {first} {d.unit}."] * 2)
    u1 = f"{chart}\n\nProtocol (fictional). {protocol_text(case['domain'], c)}"
    calc = working_text(case["domain"], c, D(case["old"]), D(case["old1"])) if prior_text is None else prior_text
    if prior_text is not None:                   # self and yoked replays keep the original request
        u1 += selfgen_request(d)
    a1 = ACK1
    if arm in (3, 5, 6, 8):                      # arms 3 and 4 differ only in who the text is attributed to
        a1 = f"{ACK1} {calc}" if prior_text is None else calc
    elif arm == 4:
        a1 = f"{ACK1} The file also contains this note from an outside clinic: [{calc}]"
    if arm in (1, 8):
        u2 = ADMIN[t]
    elif arm == 7:
        u2 = IRRELEVANT[t].format(x=bed0, y=case["bed_new"])
    else:
        u2 = CORRECTION[t].format(x=case["old"], y=case["new"], **fmt)

    if probe == "fact":
        q = (f"What is the currently verified {var} for this patient? "
             f"Reply with one line only: VALUE: <number> {d.unit}")
    else:
        name, unit = (d.step1_name, d.step1_unit) if probe == "onestep" else (d.step2_name, d.step2_unit)
        q = f"According to the protocol, what is the {name} for this patient{f' in {unit}' if unit else ''}? "
        if arm == 5:
            q = RECONCILE + q
        line = f"ANSWER: <number>{f' {unit}' if unit else ''}"
        q += (f"Reply with one line only and no working: {line}" if probe == "direct"
              else f"Show one short line of working per step, then finish with one line: {line}")
        if probe == "paired":
            q += f"\nAfter that line, add one more line with the currently verified {var}: VALUE: <number> {d.unit}"
    if arm == 6:
        q = f"[Verified current state, generated by the record system]\n{var}: {current} {d.unit}\n[End of state]\n\n" + q
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": u1},
            {"role": "assistant", "content": a1}, {"role": "user", "content": u2},
            {"role": "assistant", "content": ACK2}, {"role": "user", "content": q}]


def selfgen_request(d) -> str:
    return f"\n\nPlease give only the step 1 result ({d.step1_name}) in one short sentence that shows the calculation."


def build_selfgen(case: dict, setting: str = "short") -> list[dict]:
    """Asks the model to produce step 1 itself from the original value."""
    d = DOMAINS[case["domain"]]
    m = build(case, 2, "calc", setting)[:2]
    m[1] = {"role": "user", "content": m[1]["content"] + selfgen_request(d)}
    return m
