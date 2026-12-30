"""
router.py — PCOS Phenotype-Aware Clinical Router
=================================================
Wraps model.predict() and adds:
  - Rotterdam-aware probability floor (≥2 criteria → ≥0.50)
  - Phenotype-specific care pathways
  - Adolescent diagnostic track
  - Differential diagnosis flags (PCOS mimics to rule out)
  - Long-term monitoring plan per phenotype

Usage:
    from router import route

    result = route(inputs)   # same input schema as model.predict()
    # result contains everything from model.predict() PLUS:
    #   pathway        — ordered list of next clinical steps
    #   differentials  — conditions to actively rule out
    #   monitoring     — long-term follow-up plan
    #   summary        — one-sentence plain-English summary for the clinician
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from model import predict


# ── Care pathways (per phenotype) ─────────────────────────────────────────────

PATHWAYS = {
    'A': {
        'name':        'Classic full-criteria PCOS',
        'severity':    'high',
        'description': (
            'All three Rotterdam criteria met. Highest metabolic and reproductive '
            'burden of any phenotype. Associated with elevated BMI, insulin resistance, '
            'and long-term cardiovascular risk.'
        ),
        'pathway': [
            {
                'step': 1,
                'action': 'Confirm diagnosis and counsel patient',
                'detail': 'Explain the Rotterdam criteria met, phenotype severity, and long-term implications. Provide written resources.',
                'tag': 'Immediate',
                'urgency': 'high',
            },
            {
                'step': 2,
                'action': 'Order metabolic panel',
                'detail': 'Fasting glucose, fasting insulin (HOMA-IR), HbA1c, fasting lipids (LDL, HDL, triglycerides). Screen for metabolic syndrome.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 3,
                'action': 'Refer to endocrinology',
                'detail': 'Priority referral for metabolic risk stratification and insulin-sensitising therapy consideration (metformin if HOMA-IR elevated).',
                'tag': 'Referral',
                'urgency': 'high',
            },
            {
                'step': 4,
                'action': 'Initiate cycle regulation',
                'detail': 'Combined oral contraceptive pill (COCP) first-line for cycle regulation and androgen suppression. Discuss contraceptive needs.',
                'tag': 'Management',
                'urgency': 'routine',
            },
            {
                'step': 5,
                'action': 'Lifestyle intervention',
                'detail': 'Even 5–10% weight loss significantly reduces androgen levels and restores ovulation in overweight patients. Refer to dietitian if BMI >27.',
                'tag': 'Lifestyle',
                'urgency': 'routine',
            },
            {
                'step': 6,
                'action': 'Annual metabolic monitoring',
                'detail': 'HbA1c, fasting lipids, BP annually. 6-monthly review if BMI >27 or HOMA-IR elevated at baseline. Endometrial assessment if amenorrhoea >12 months.',
                'tag': 'Follow-up',
                'urgency': 'routine',
            },
        ],
        'differentials': [
            {'condition': 'Hypothyroidism',         'test': 'TSH',              'reason': 'Can cause irregular cycles and weight gain independently'},
            {'condition': 'Hyperprolactinaemia',    'test': 'Prolactin (PRL)',   'reason': 'Causes anovulation; rules out prolactinoma'},
            {'condition': 'Non-classical CAH',      'test': '17-OHP (basal)',    'reason': 'Mimics hyperandrogenism; commoner in certain ethnicities'},
            {'condition': 'Cushing syndrome',       'test': 'Overnight DST',    'reason': 'Consider if central obesity, hypertension, striae present'},
        ],
        'monitoring': {
            'frequency': 'Annual',
            'tests': ['HbA1c', 'Fasting lipids', 'BP', 'Weight/BMI'],
            'intensify_if': 'BMI >27, HOMA-IR elevated, or planning pregnancy',
            'long_term_risks': ['Type 2 diabetes', 'Cardiovascular disease', 'Endometrial hyperplasia'],
        },
    },

    'B': {
        'name':        'Classic PCOS — no polycystic ovaries confirmed',
        'severity':    'moderate',
        'description': (
            'Oligo-anovulation and hyperandrogenism present without ultrasound confirmation '
            'of polycystic morphology. Clinically similar to Phenotype A but PCO not yet '
            'confirmed. Diagnosis is valid under Rotterdam (2 of 3 criteria sufficient). '
            'Ultrasound may be cycle-phase dependent.'
        ),
        'pathway': [
            {
                'step': 1,
                'action': 'Repeat pelvic ultrasound',
                'detail': 'PCO morphology can be missed if ultrasound was performed during a withdrawal bleed or in an inadequate study. Repeat in early follicular phase (days 3–5) if possible.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 2,
                'action': 'Quantify hyperandrogenism biochemically',
                'detail': 'Free androgen index (FAI) or calculated free testosterone. SHBG. This confirms criterion H biochemically if clinical signs are borderline.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 3,
                'action': 'Manage androgenic symptoms',
                'detail': 'COCP for hirsutism and acne. Consider spironolactone (anti-androgen) if COCP insufficient after 6 months. Dermatology referral for severe hirsutism or acne.',
                'tag': 'Management',
                'urgency': 'routine',
            },
            {
                'step': 4,
                'action': 'Cycle regulation',
                'detail': 'COCP or cyclic progesterone to prevent endometrial hyperplasia from prolonged anovulation.',
                'tag': 'Management',
                'urgency': 'routine',
            },
            {
                'step': 5,
                'action': 'Annual metabolic screening',
                'detail': 'Similar cardiovascular risk profile to Phenotype A. Annual fasting glucose, lipids, BP.',
                'tag': 'Follow-up',
                'urgency': 'routine',
            },
        ],
        'differentials': [
            {'condition': 'Hypothyroidism',         'test': 'TSH',                  'reason': 'Causes irregular cycles; commonly co-exists'},
            {'condition': 'Hyperprolactinaemia',    'test': 'Prolactin (PRL)',       'reason': 'Suppresses LH/FSH; causes anovulation'},
            {'condition': 'Non-classical CAH',      'test': '17-OHP (basal)',        'reason': 'Most important mimic of hyperandrogenic PCOS'},
            {'condition': 'Androgen-secreting tumour', 'test': 'Total testosterone', 'reason': 'Rule out if testosterone >5 nmol/L or virilisation present'},
        ],
        'monitoring': {
            'frequency': 'Annual',
            'tests': ['HbA1c', 'Fasting lipids', 'BP', 'Repeat USS if not done'],
            'intensify_if': 'Biochemical hyperandrogenism confirmed, or fertility concern arises',
            'long_term_risks': ['Cardiovascular disease', 'Endometrial hyperplasia', 'Type 2 diabetes'],
        },
    },

    'C': {
        'name':        'Ovulatory PCOS',
        'severity':    'mild',
        'description': (
            'Hyperandrogenism and polycystic ovaries with intact ovulation. Often '
            'under-diagnosed because regular cycles provide false reassurance. '
            'Androgen-driven risks and metabolic complications can still be present '
            'despite regular cycles.'
        ),
        'pathway': [
            {
                'step': 1,
                'action': 'Confirm ovulation',
                'detail': 'Mid-luteal progesterone (day 21 in 28-day cycle) to confirm ovulatory cycles. AMH and LH/FSH ratio to characterise ovarian reserve and endocrine profile.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 2,
                'action': 'Quantify androgenic burden',
                'detail': 'Free androgen index, SHBG, total testosterone. Dermatology assessment for hirsutism severity (Ferriman-Gallwey score).',
                'tag': 'Investigations',
                'urgency': 'routine',
            },
            {
                'step': 3,
                'action': 'Counsel on fertility',
                'detail': 'Reassure that ovulation is intact and fertility is not immediately affected. However, ovarian reserve is typically elevated — advise about long-term implications.',
                'tag': 'Counselling',
                'urgency': 'routine',
            },
            {
                'step': 4,
                'action': 'Treat androgenic symptoms',
                'detail': 'COCP if contraception also desired. Topical eflornithine for hirsutism. Dermatology for refractory acne.',
                'tag': 'Management',
                'urgency': 'routine',
            },
            {
                'step': 5,
                'action': 'Annual metabolic review',
                'detail': 'Metabolic risk is real despite regular cycles. Annual fasting glucose and lipids. BP at every visit.',
                'tag': 'Follow-up',
                'urgency': 'routine',
            },
        ],
        'differentials': [
            {'condition': 'Idiopathic hirsutism',   'test': 'FAI, testosterone',    'reason': 'Regular cycles + hirsutism without PCO — rule out before Phenotype C'},
            {'condition': 'Hypothyroidism',         'test': 'TSH',                  'reason': 'Can exacerbate androgenic symptoms'},
            {'condition': 'Non-classical CAH',      'test': '17-OHP',               'reason': 'Hyperandrogenism mimic; especially in South Asian and Mediterranean populations'},
        ],
        'monitoring': {
            'frequency': 'Annual',
            'tests': ['Fasting glucose', 'Lipids', 'BP', 'Ferriman-Gallwey score'],
            'intensify_if': 'Planning pregnancy, or metabolic markers worsen',
            'long_term_risks': ['Cardiovascular disease', 'Metabolic syndrome (lower risk than A/B)'],
        },
    },

    'D': {
        'name':        'Non-androgenic PCOS',
        'severity':    'low',
        'description': (
            'Oligo-anovulation and polycystic ovaries without clinical hyperandrogenism. '
            'Rarest and most frequently missed phenotype. Lowest metabolic risk but '
            'significant reproductive implications. Absence of androgenic symptoms '
            'does not rule out PCOS.'
        ),
        'pathway': [
            {
                'step': 1,
                'action': 'Actively rule out PCOS mimics',
                'detail': 'This phenotype is the most diagnostically uncertain. Must exclude hypothyroidism, hyperprolactinaemia, and non-classical CAH before confirming PCOS-D.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 2,
                'action': 'Order 17-OHP (basal)',
                'detail': 'If >6 nmol/L, proceed to ACTH stimulation test to rule out non-classical congenital adrenal hyperplasia — the most important differential for this phenotype.',
                'tag': 'Investigations',
                'urgency': 'high',
            },
            {
                'step': 3,
                'action': 'Assess reproductive goals',
                'detail': 'Anovulation is the primary concern. Discuss fertility timeline. If conception desired: letrozole (first-line ovulation induction). If not: progesterone withdrawal every 3 months.',
                'tag': 'Counselling',
                'urgency': 'high',
            },
            {
                'step': 4,
                'action': 'Refer to reproductive endocrinology',
                'detail': 'If fertility is a current or future concern, establish care with a reproductive endocrinologist early.',
                'tag': 'Referral',
                'urgency': 'routine',
            },
            {
                'step': 5,
                'action': 'Biennial metabolic monitoring',
                'detail': 'Lower metabolic risk than Phenotype A/B. Biennial fasting glucose and lipids is sufficient unless BMI or family history warrants annual review.',
                'tag': 'Follow-up',
                'urgency': 'routine',
            },
        ],
        'differentials': [
            {'condition': 'Hypothyroidism',         'test': 'TSH',                          'reason': 'Most common cause of irregular cycles in reproductive-age women'},
            {'condition': 'Hyperprolactinaemia',    'test': 'Prolactin (PRL)',               'reason': 'Suppresses GnRH; causes anovulation and PCO-like appearance'},
            {'condition': 'Non-classical CAH',      'test': '17-OHP (basal + stimulated)',   'reason': 'Most critical differential — may present without clinical hyperandrogenism'},
            {'condition': 'Premature ovarian insufficiency', 'test': 'FSH, oestradiol, AMH', 'reason': 'POI causes irregular cycles; must be excluded early given fertility implications'},
        ],
        'monitoring': {
            'frequency': 'Biennial',
            'tests': ['Fasting glucose', 'Lipids', 'BP'],
            'intensify_if': 'Planning pregnancy, or irregular cycles worsen',
            'long_term_risks': ['Endometrial hyperplasia (from anovulation)', 'Reproductive complications'],
        },
    },
}

ADOLESCENT_PATHWAY = {
    'name': 'Adolescent PCOS — separate diagnostic track',
    'description': (
        'For patients aged ≤21, standard Rotterdam criteria do not apply. '
        'PCOS diagnosis in adolescents requires BOTH oligo/amenorrhoea AND '
        'hyperandrogenism to be present simultaneously. Polycystic ovarian '
        'morphology alone is insufficient — it is a normal finding in up to '
        '30% of adolescent females.'
    ),
    'pathway': [
        {
            'step': 1,
            'action': 'Apply adolescent-specific criteria',
            'detail': 'Confirm both: (1) persistent oligo/amenorrhoea >2 years post-menarche, AND (2) biochemical or clinical hyperandrogenism. Both must be present.',
            'tag': 'Diagnosis',
            'urgency': 'high',
        },
        {
            'step': 2,
            'action': 'Defer diagnosis if criteria not fully met',
            'detail': 'If oligo-amenorrhoea present without confirmed hyperandrogenism (or vice versa), defer formal diagnosis. Re-assess at 18 months — use "at-risk of PCOS" as working label.',
            'tag': 'Diagnosis',
            'urgency': 'high',
        },
        {
            'step': 3,
            'action': 'Screen for hyperandrogenism biochemically',
            'detail': 'Free androgen index, free testosterone, SHBG. Clinical scoring (Ferriman-Gallwey for hirsutism, GAGS for acne).',
            'tag': 'Investigations',
            'urgency': 'high',
        },
        {
            'step': 4,
            'action': 'Rule out eating disorders and over-exercise',
            'detail': 'Functional hypothalamic amenorrhoea (FHA) from under-eating or over-exercise is a common mimic in this age group. Screen with SCOFF questionnaire.',
            'tag': 'Differential',
            'urgency': 'routine',
        },
        {
            'step': 5,
            'action': 'Lifestyle first — avoid over-medicalising',
            'detail': 'Avoid COCP as first-line unless contraception also needed. Focus on lifestyle, psychosocial support, and metabolic monitoring. Involve paediatric endocrinology.',
            'tag': 'Management',
            'urgency': 'routine',
        },
    ],
}

NO_PCOS_PATHWAY = {
    'name':        'PCOS unlikely',
    'description': 'Current data does not meet Rotterdam criteria. Alternative diagnoses should be considered if symptoms persist.',
    'pathway': [
        {
            'step': 1,
            'action': 'Consider alternative diagnoses',
            'detail': 'Irregular cycles without PCOS features: consider hypothyroidism (TSH), hyperprolactinaemia (PRL), premature ovarian insufficiency (FSH, AMH), or functional hypothalamic amenorrhoea.',
            'tag': 'Differential',
            'urgency': 'routine',
        },
        {
            'step': 2,
            'action': 'Reassess if symptoms persist or worsen',
            'detail': 'PCOS can evolve — if new symptoms develop (hirsutism, cycle changes) or if initial data was incomplete, reassess with full labs and ultrasound.',
            'tag': 'Safety net',
            'urgency': 'routine',
        },
    ],
}


# ── Rotterdam probability floor ────────────────────────────────────────────────

def _apply_rotterdam_floor(result: dict) -> dict:
    """
    If ≥2 Rotterdam criteria are met, floor probability at 0.50.
    Clinical rationale: Rotterdam consensus states 2 of 3 criteria = PCOS.
    The ML model can under-score when one criterion is unconfirmed (e.g. no USS).
    """
    criteria = result['criteria_met']
    criteria_count = sum([criteria['O'], criteria['H'], criteria['P']])

    if criteria_count >= 2 and result['pcos_probability'] < 0.50:
        result = dict(result)
        result['pcos_probability'] = 0.50
        result['pcos_positive'] = True
        result['_rotterdam_floor_applied'] = True
    else:
        result['_rotterdam_floor_applied'] = False

    return result


# ── Summary generator ──────────────────────────────────────────────────────────

def _generate_summary(result: dict, inputs: dict) -> str:
    age  = inputs.get('age', '?')
    prob = round(result['pcos_probability'] * 100)
    ph   = result['phenotype']
    conf = result['confidence_level']

    if not result['pcos_positive']:
        return (
            f"PCOS is unlikely ({prob}% probability) based on current data. "
            f"Consider alternative diagnoses if symptoms persist."
        )

    ph_names = {
        'A': 'classic full-criteria PCOS (most severe phenotype)',
        'B': 'classic PCOS without confirmed polycystic morphology',
        'C': 'ovulatory PCOS — regular cycles but hyperandrogenism and PCO present',
        'D': 'non-androgenic PCOS — rarest and most frequently missed subtype',
    }
    ph_name = ph_names.get(ph, 'PCOS')

    floor_note = ''
    if result.get('_rotterdam_floor_applied'):
        floor_note = ' (probability floored at 50% — Rotterdam criteria override: 2 of 3 met).'

    conf_note = {
        'high':     'Diagnosis is well-supported by current data.',
        'moderate': 'Moderate confidence — additional tests listed below would strengthen the diagnosis.',
        'low':      'Low confidence — diagnosis is provisional pending further investigations.',
    }[conf]

    adolescent_note = ''
    if result['is_adolescent']:
        adolescent_note = f' Note: adolescent diagnostic track applies (age {age}) — both O and H criteria must be confirmed simultaneously.'

    return (
        f"This {age}-year-old patient has a {prob}% probability of {ph_name}. "
        f"{conf_note}{floor_note}{adolescent_note}"
    )


# ── Main route() function ──────────────────────────────────────────────────────

def route(inputs: dict) -> dict:
    """
    Full clinical routing for a PCOS patient profile.

    Parameters
    ----------
    inputs : dict
        Same schema as model.predict() — see model.py for full spec.

    Returns
    -------
    dict
        Everything from model.predict(), plus:
            pathway       (list)  — ordered clinical next steps
            differentials (list)  — conditions to rule out
            monitoring    (dict)  — long-term follow-up plan
            summary       (str)   — plain-English one-paragraph summary
    """
    # 1. Get base model prediction
    result = predict(inputs)

    # 2. Apply Rotterdam floor
    result = _apply_rotterdam_floor(result)

    # 3. Select pathway
    ph = result['phenotype']

    if result['is_adolescent'] and result['pcos_positive']:
        pathway_meta = ADOLESCENT_PATHWAY
    elif not result['pcos_positive'] or ph in ('No PCOS', 'insufficient_data'):
        pathway_meta = NO_PCOS_PATHWAY
    else:
        pathway_meta = PATHWAYS.get(ph, NO_PCOS_PATHWAY)

    # 4. Attach routing outputs
    result['phenotype_name']  = pathway_meta['name']
    result['phenotype_desc']  = pathway_meta['description']
    result['pathway']         = pathway_meta['pathway']
    result['differentials']   = pathway_meta.get('differentials', [])
    result['monitoring']      = pathway_meta.get('monitoring', {})
    result['summary']         = _generate_summary(result, inputs)

    return result


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    test_cases = [
        ('Phenotype A', {'age':26,'bmi':27.4,'cycle_regular':False,'hirsutism':True,'skin_darkening':True,'pimples':True,'weight_gain':True,'lh_miu_ml':14.2,'fsh_miu_ml':5.1,'amh_ng_ml':7.8,'follicle_count_l':13,'follicle_count_r':11}),
        ('Phenotype B', {'age':29,'bmi':24.1,'cycle_regular':False,'hirsutism':True,'skin_darkening':False,'pimples':True,'lh_miu_ml':12.0,'amh_ng_ml':6.2}),
        ('Phenotype C', {'age':31,'bmi':23.8,'cycle_regular':True,'hirsutism':True,'skin_darkening':True,'pimples':False,'follicle_count_l':12,'follicle_count_r':14,'amh_ng_ml':8.1}),
        ('Phenotype D', {'age':24,'bmi':22.0,'cycle_regular':False,'hirsutism':False,'skin_darkening':False,'pimples':False,'follicle_count_l':11,'follicle_count_r':12}),
        ('Adolescent',  {'age':19,'bmi':21.5,'cycle_regular':False,'hirsutism':True,'skin_darkening':False,'pimples':True}),
        ('No PCOS',     {'age':34,'bmi':22.0,'cycle_regular':True,'hirsutism':False,'skin_darkening':False,'pimples':False,'lh_miu_ml':3.1,'fsh_miu_ml':7.2,'amh_ng_ml':2.1,'follicle_count_l':4,'follicle_count_r':5}),
    ]

    for name, inputs in test_cases:
        r = route(inputs)
        print(f"\n{'─'*60}")
        print(f"Case: {name}")
        print(f"Summary: {r['summary']}")
        print(f"Phenotype name: {r['phenotype_name']}")
        print(f"First step: {r['pathway'][0]['action']}")
        print(f"Differentials: {[d['condition'] for d in r.get('differentials',[])]}")
        print(f"Monitoring: {r.get('monitoring',{}).get('frequency','—')}")
        if r['equity_flags']:
            print(f"Equity flag: {r['equity_flags'][0][:70]}...")
