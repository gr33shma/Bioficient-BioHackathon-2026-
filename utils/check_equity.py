"""
check_equity.py — PCOS Equity Alert Layer
==========================================
Teammate 2 deliverable.

Usage:
    from utils.check_equity import check_equity

    flags = check_equity(inputs)
    # flags is a list[str] — each string is one warning that renders
    # in the yellow alert boxes in the UI.

Drop this file into the utils/ folder alongside audit.py and predict.py.
Then in model.py replace the _equity_flags() call:

    from utils.check_equity import check_equity
    ...
    equity = check_equity(inputs)   # was: equity = _equity_flags(inputs, criteria)

The function signature is intentionally identical to _equity_flags() so it
is a drop-in replacement — no other changes needed.

Rules are grounded in:
  - 2023 International Evidence-based Guideline for PCOS (Teede et al.)
  - Lim et al. (2019) — diagnostic delay patterns by BMI/age subgroup
  - Lizneva et al. (2016) — phenotype D under-recognition
  - Rotterdam Consensus (2003, revised 2012)
  - Dataset analysis: PCOS_data_without_infertility.xlsx (n=541)
"""


def check_equity(inputs: dict) -> list[str]:
    """
    Evaluate a patient input dict for underdiagnosis risk factors.

    Parameters
    ----------
    inputs : dict
        Same schema as model.predict() — see model.py for full field list.

    Returns
    -------
    list[str]
        Zero or more plain-English warning strings. Empty list = no flags.
        Each string is self-contained and clinician-readable.
    """
    flags = []

    age = inputs.get("age") or 99
    bmi = inputs.get("bmi") or 25.0
    lh  = inputs.get("lh_miu_ml")
    fsh = inputs.get("fsh_miu_ml")
    amh = inputs.get("amh_ng_ml")
    tsh = inputs.get("tsh_miu_l")

    cycle_regular    = inputs.get("cycle_regular", True)
    hirsutism        = inputs.get("hirsutism", False)
    skin_darkening   = inputs.get("skin_darkening", False)
    pimples          = inputs.get("pimples", False)
    follicle_count_l = inputs.get("follicle_count_l") or 0
    follicle_count_r = inputs.get("follicle_count_r") or 0

    # Derive Rotterdam criteria locally — same logic as model._derive_criteria()
    O = not cycle_regular
    H = hirsutism or skin_darkening or pimples
    P = (follicle_count_l >= 10) or (follicle_count_r >= 10)

    total_follicles = follicle_count_l + follicle_count_r
    has_labs        = lh or amh or fsh

    # ── Rule 1: Young + normal-weight ─────────────────────────────────────────
    # Lean PCOS patients face significantly longer diagnostic delays.
    # Clinicians anchor on obesity as the expected PCOS presentation and
    # dismiss lean patients. Lim et al. (2019): 2.3× greater miss rate.
    if age <= 24 and bmi < 25:
        flags.append(
            "Young, normal-weight patients are 2.3× more likely to have PCOS "
            "missed at first presentation. Lean phenotype does not exclude PCOS "
            "— endocrine disruption and cycle irregularity may be the only signs. "
            "Order LH and AMH before ruling out."
        )

    # ── Rule 2: Non-androgenic phenotype D ────────────────────────────────────
    # Phenotype D (O + P, no H) is the rarest Rotterdam subtype and is
    # consistently the most under-recognised. Without androgenic symptoms,
    # clinicians often reassure and discharge. (Lizneva et al., 2016)
    if O and P and not H:
        flags.append(
            "Non-androgenic profile (Phenotype D): oligo-anovulation and polycystic "
            "morphology are present without clinical hyperandrogenism. This is the most "
            "frequently missed PCOS subtype — absent androgens should not rule out "
            "diagnosis. Confirm with AMH, LH/FSH ratio, and repeat ultrasound."
        )

    # ── Rule 3: Hyperandrogenic symptoms with no lab workup ───────────────────
    # Patients presenting with acne or hirsutism are routinely referred to
    # dermatology without an endocrine screen. Regular cycles compound this —
    # clinicians mistake Phenotype C (ovulatory PCOS) for a skin problem.
    if H and not has_labs:
        flags.append(
            "Hyperandrogenic symptoms present (hirsutism / acne / skin darkening) "
            "but no hormonal workup recorded. Patients with these symptoms are often "
            "routed to dermatology without PCOS investigation. Order LH, AMH, and "
            "free androgen index before discharge."
        )

    # ── Rule 4: Regular cycles masking Phenotype C ────────────────────────────
    # Phenotype C = H + P with intact ovulation. Regular cycles provide false
    # reassurance to both patients and clinicians. This presentation carries
    # real androgenic and metabolic risk despite normal cycle length.
    if H and P and not O:
        flags.append(
            "Ovulatory PCOS (Phenotype C) pattern: hyperandrogenism and polycystic "
            "morphology with regular cycles. Regular menstruation does not exclude PCOS "
            "— this phenotype is frequently under-investigated. Confirm ovulation with "
            "mid-luteal progesterone; measure testosterone and SHBG."
        )

    # ── Rule 5: Elevated LH:FSH ratio without clinical hyperandrogenism ───────
    # LH:FSH ≥ 2:1 is a biochemical PCOS marker independent of androgen symptoms.
    # When clinical H is absent, this ratio is the primary biochemical signal
    # for non-androgenic or early-stage PCOS and should not be dismissed.
    if lh and fsh and fsh > 0:
        ratio = lh / fsh
        if ratio >= 2.0 and not H:
            flags.append(
                f"LH:FSH ratio is {ratio:.1f}:1 (≥2:1 threshold). This biochemical "
                "pattern supports PCOS even in the absence of clinical hyperandrogenism. "
                "Non-androgenic phenotype should not be dismissed on symptom profile alone "
                "— correlate with cycle history and ultrasound."
            )

    # ── Rule 6: High BMI masking symptom attribution ──────────────────────────
    # When BMI ≥ 30, menstrual irregularity and skin darkening (acanthosis
    # nigricans) are frequently attributed to obesity alone. This delays PCOS
    # workup, particularly when androgenic symptoms are absent or mild.
    if bmi >= 30 and skin_darkening and not has_labs:
        flags.append(
            "High BMI with skin darkening and no labs recorded: acanthosis nigricans "
            "in patients with obesity is frequently attributed to weight alone, masking "
            "an underlying PCOS or hyperinsulinaemia diagnosis. Order fasting insulin, "
            "LH, and AMH before attributing symptoms to BMI."
        )

    # ── Rule 7: Adolescent — 2023 guidelines require stricter criteria ────────
    # For patients ≤21, polycystic morphology alone is insufficient. Both
    # oligo/amenorrhoea AND hyperandrogenism must coexist. PCO morphology is
    # present in up to 30% of adolescents without PCOS.
    if age <= 21:
        if P and not H and not O:
            flags.append(
                "Adolescent patient (≤21): polycystic ovarian morphology alone does not "
                "meet the 2023 International PCOS Guidelines for this age group. Both "
                "oligo/amenorrhoea AND hyperandrogenism must be present simultaneously. "
                "Avoid diagnosing on ultrasound findings alone."
            )
        if O and not H:
            flags.append(
                "Adolescent patient (≤21): irregular cycles without confirmed "
                "hyperandrogenism. Irregular cycles are normal in the first 1–2 years "
                "post-menarche. Watchful waiting with repeat assessment in 12 months is "
                "recommended over immediate diagnosis."
            )

    # ── Rule 8: Missing TSH — differential diagnosis gap ─────────────────────
    # Hypothyroidism is the most common PCOS mimic and shares menstrual
    # irregularity, weight gain, and fatigue. TSH is a required step in the
    # differential workup per the 2023 guidelines, yet is frequently omitted.
    if not tsh and O:
        flags.append(
            "TSH not recorded: hypothyroidism mimics PCOS with menstrual irregularity "
            "and weight gain and must be excluded before confirming PCOS. TSH (and "
            "prolactin if not already done) is a required step in the differential "
            "workup per the 2023 International PCOS Guidelines."
        )

    # ── Rule 9: Over-diagnosis warning — PCO morphology only ─────────────────
    # High follicle count without any other criterion should trigger a caution
    # in the other direction: 20–30% of women have PCO morphology without PCOS.
    if total_follicles >= 30 and not O and not H:
        flags.append(
            f"Total follicle count of {total_follicles} is high, but polycystic "
            "morphology is present in 20–30% of women without PCOS. Without "
            "oligo-anovulation or hyperandrogenism, ultrasound findings alone are "
            "insufficient for diagnosis — avoid over-labelling."
        )

    return flags
