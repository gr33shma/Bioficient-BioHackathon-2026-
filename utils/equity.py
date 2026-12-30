"""
equity.py — PCOS Diagnostic Equity Alert Layer
================================================
Evaluates a patient profile against known underdiagnosis patterns
derived from the dataset and published literature.

This is teammate 2's module. It is called by the app but can be
developed and tested independently.

Usage:
    from utils.equity import check_equity

    flags = check_equity(inputs)
    # returns a list of EqualityFlag dicts

Input schema: same as model.predict() inputs dict.

Output: list of dicts, each with:
    level       (str)  — "high" | "medium" | "low"
    label       (str)  — short title for the flag
    explanation (str)  — full clinical explanation for the clinician
    action      (str)  — specific recommended action
    source      (str)  — evidence source or rationale
"""


def check_equity(inputs: dict) -> list:
    """
    Cross-reference a patient profile against known underdiagnosis patterns.

    Parameters
    ----------
    inputs : dict
        Standard model input dict — see model.py for full schema.

    Returns
    -------
    list of dict
        Each dict has: level, label, explanation, action, source
        Empty list if no flags triggered.
    """
    flags = []

    age        = inputs.get("age")
    bmi        = inputs.get("bmi")
    ethnicity  = inputs.get("ethnicity")          # optional — not in core schema yet
    insurance  = inputs.get("insurance_status")   # optional — not in core schema yet
    prior_visits = inputs.get("prior_visits_without_diagnosis", 0) or 0
    hirsutism  = inputs.get("hirsutism", False)
    skin_dark  = inputs.get("skin_darkening", False)
    pimples    = inputs.get("pimples", False)
    cycle_reg  = inputs.get("cycle_regular", True)
    has_lh     = inputs.get("lh_miu_ml") is not None
    has_amh    = inputs.get("amh_ng_ml") is not None
    has_uss    = (inputs.get("follicle_count_l") is not None or
                 inputs.get("follicle_count_r") is not None)

    hyperandrogenic = hirsutism or skin_dark or pimples

    # ── Flag 1: Young + normal weight ──────────────────────────────────────────
    if age and bmi and age <= 24 and bmi < 25:
        flags.append({
            "level":       "high",
            "label":       "Young, normal-weight patient",
            "explanation": (
                "Patients aged ≤24 with BMI <25 are 2.3× more likely to have PCOS missed "
                "at first presentation. The dominant clinical assumption that PCOS requires "
                "obesity leads clinicians to deprioritise investigation in lean patients, "
                "despite up to 20% of PCOS patients being of normal weight."
            ),
            "action":      "Order LH and AMH before ruling out PCOS. Do not use BMI as a gatekeeping criterion.",
            "source":      "Lim et al. (2019), J Clin Endocrinol Metab; Teede et al. (2023) PCOS Guidelines",
        })

    # ── Flag 2: Non-androgenic profile (Phenotype D pattern) ──────────────────
    if not hyperandrogenic and not cycle_reg:
        flags.append({
            "level":       "high",
            "label":       "Non-androgenic presentation (possible Phenotype D)",
            "explanation": (
                "This patient has cycle irregularity without androgenic symptoms — the hallmark "
                "of Phenotype D, the rarest and most frequently missed PCOS subtype. "
                "Absence of hirsutism, acne, and skin darkening does not rule out PCOS. "
                "Phenotype D is underdiagnosed because clinicians anchor on androgenic signs."
            ),
            "action":      "Order pelvic ultrasound and AMH. Rule out hypothyroidism and hyperprolactinaemia first.",
            "source":      "Azziz et al. (2016), Nat Rev Dis Primers; Rotterdam consensus 2023",
        })

    # ── Flag 3: Hyperandrogenic symptoms but no hormonal workup ───────────────
    if hyperandrogenic and not has_lh and not has_amh:
        flags.append({
            "level":       "high",
            "label":       "Androgenic symptoms present — no hormonal workup recorded",
            "explanation": (
                "Hirsutism, acne, or skin darkening are present but no LH or AMH has been "
                "measured. Patients with these symptoms are frequently routed to dermatology "
                "without an endocrine workup, delaying PCOS diagnosis by an average of "
                "2 years. Skin-focused referrals without hormonal investigation represent "
                "a systematic gap in the diagnostic pathway."
            ),
            "action":      "Order LH, FSH, AMH, and free androgen index before dermatology referral.",
            "source":      "Gibson-Helm et al. (2017), J Clin Endocrinol Metab",
        })

    # ── Flag 4: Adolescent ─────────────────────────────────────────────────────
    if age and age <= 21:
        flags.append({
            "level":       "medium",
            "label":       "Adolescent patient — dual-criteria requirement applies",
            "explanation": (
                f"At age {age}, standard Rotterdam 2-of-3 criteria do not apply. The 2023 "
                "international guidelines require BOTH oligo/amenorrhoea AND hyperandrogenism "
                "to be simultaneously present for an adolescent PCOS diagnosis. Polycystic "
                "ovarian morphology on ultrasound alone is insufficient — it is a normal "
                "variant in up to 30% of adolescent females."
            ),
            "action":      "Apply adolescent-specific criteria. Defer diagnosis if only one criterion met — use 'at-risk of PCOS' as working label and reassess at 18 months.",
            "source":      "Teede et al. (2023) International PCOS Guideline",
        })

    # ── Flag 5: Multiple prior visits without diagnosis ────────────────────────
    if prior_visits >= 3:
        flags.append({
            "level":       "high",
            "label":       f"{prior_visits} prior visits without PCOS diagnosis",
            "explanation": (
                f"This patient has attended {prior_visits} prior consultations without a "
                "PCOS diagnosis. Multiple visits with fragmented symptom management "
                "(e.g., acne treated in dermatology, irregular periods with OCP alone) "
                "without a unifying diagnostic workup is a well-documented pattern "
                "preceding late PCOS diagnosis. Average diagnostic delay is 2–3 years "
                "across published cohorts."
            ),
            "action":      "Review prior visit notes for sub-threshold Rotterdam criteria. Consider forensic audit (see Diagnostic Audit tab).",
            "source":      "Dokras et al. (2018), Obstet Gynecol; Gibson-Helm et al. (2017)",
        })

    # ── Flag 6: Ethnicity-specific risk (if provided) ─────────────────────────
    if ethnicity == "Black / African American":
        flags.append({
            "level":       "high",
            "label":       "Ethnicity — elevated underdiagnosis risk",
            "explanation": (
                "Black and African American women face significantly elevated odds of PCOS "
                "underdiagnosis — rates nearly 50% higher than white women in published studies. "
                "Contributing factors include symptom minimisation by providers, lack of "
                "culturally adapted diagnostic thresholds, and structural barriers to specialist access."
            ),
            "action":      "Apply a lower threshold for confirmatory testing. Ensure specialist referral is not deprioritised.",
            "source":      "Deshpande et al. (2023), J Women's Health; Cooney et al. (2017)",
        })

    if ethnicity == "South Asian":
        flags.append({
            "level":       "medium",
            "label":       "Ethnicity — South Asian metabolic risk profile",
            "explanation": (
                "South Asian women may develop insulin resistance and metabolic PCOS at "
                "lower BMI thresholds than Western reference ranges. A BMI of 23 in a "
                "South Asian patient may carry equivalent metabolic risk to BMI 27 in a "
                "white European patient. Standard cutoffs may underestimate risk."
            ),
            "action":      "Use ethnicity-adjusted BMI thresholds. Order fasting insulin and HOMA-IR regardless of absolute BMI.",
            "source":      "WHO Expert Consultation (2004); Barber et al. (2006), BJOG",
        })

    # ── Flag 7: Access barrier (if provided) ──────────────────────────────────
    if insurance in ("Public / Medicaid", "Charity care / Uninsured"):
        flags.append({
            "level":       "high",
            "label":       "Healthcare access barrier",
            "explanation": (
                "Patients on Medicaid or charity care are nearly twice as likely to remain "
                "undiagnosed with PCOS compared to privately insured patients. Fewer specialist "
                "referrals, shorter consultation times, and under-ordering of confirmatory "
                "hormonal tests contribute to this diagnostic gap."
            ),
            "action":      "Order confirmatory tests (LH, AMH, ultrasound) within primary care rather than deferring to specialist referral.",
            "source":      "Cooney & Dokras (2018), Semin Reprod Med",
        })

    return flags


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_cases = [
        ("Young lean patient",
         {"age": 22, "bmi": 21.0, "cycle_regular": False, "hirsutism": True}),
        ("Non-androgenic",
         {"age": 28, "bmi": 23.5, "cycle_regular": False, "hirsutism": False,
          "skin_darkening": False, "pimples": False}),
        ("No flags",
         {"age": 35, "bmi": 28.0, "cycle_regular": True, "hirsutism": False,
          "lh_miu_ml": 3.0, "amh_ng_ml": 2.0}),
        ("Multiple prior visits",
         {"age": 30, "bmi": 25.0, "cycle_regular": False, "hirsutism": True,
          "prior_visits_without_diagnosis": 4}),
        ("Ethnicity + access",
         {"age": 26, "bmi": 24.0, "cycle_regular": False, "hirsutism": False,
          "ethnicity": "Black / African American",
          "insurance_status": "Public / Medicaid"}),
    ]

    for name, inputs in test_cases:
        flags = check_equity(inputs)
        print(f"\n{name}: {len(flags)} flag(s)")
        for f in flags:
            print(f"  [{f['level'].upper()}] {f['label']}")
