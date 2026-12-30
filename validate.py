

import sys, os, pandas as pd, numpy as np
sys.path.insert(0, '.')
from router import route

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'pcos_labelled.csv')

df = pd.read_csv(DATA_PATH)
df = df[df['phenotype'] != 'Unclassified'].copy()

# ── Level 3: Full test suite ──────────────────────────────────────────────────
print("=" * 55)
print("LEVEL 3 — FULL VALIDATION SUITE")
print("=" * 55)

# Test A: PCOS detection accuracy
print("\n[A] PCOS detection (all 540 patients)")
tp = tn = fp = fn = 0
for _, row in df.iterrows():
    inputs = {
        'age': row['Age (yrs)'], 'bmi': row['BMI'],
        'cycle_regular': row['Cycle(R/I)'] == 2,
        'hirsutism': bool(row['hair growth(Y/N)']),
        'skin_darkening': bool(row['Skin darkening (Y/N)']),
        'pimples': bool(row['Pimples(Y/N)']),
        'lh_miu_ml': row['LH(mIU/mL)'], 'fsh_miu_ml': row['FSH(mIU/mL)'],
        'amh_ng_ml': row['AMH(ng/mL)'],
        'follicle_count_l': int(row['Follicle No. (L)']),
        'follicle_count_r': int(row['Follicle No. (R)']),
    }
    r = route(inputs)
    actual = row['PCOS (Y/N)']
    pred   = int(r['pcos_positive'])
    if actual == 1 and pred == 1: tp += 1
    elif actual == 0 and pred == 0: tn += 1
    elif actual == 0 and pred == 1: fp += 1
    elif actual == 1 and pred == 0: fn += 1

recall    = tp / (tp + fn)
precision = tp / (tp + fp)
f1        = 2 * precision * recall / (precision + recall)
print(f"  TP={tp}  TN={tn}  FP={fp}  FN={fn}")
print(f"  Recall (sensitivity): {recall*100:.1f}%  ← missed PCOS: {fn}")
print(f"  Precision:            {precision*100:.1f}%")
print(f"  F1:                   {f1:.3f}")

# Test B: Equity flags on known high-risk profiles
print("\n[B] Equity flag tests")
equity_cases = [
    ('Young normal-weight',  {'age':22,'bmi':21.0,'cycle_regular':False,'hirsutism':False,'skin_darkening':True,'pimples':False}, 'Young, normal-weight'),
    ('Phenotype D profile',  {'age':28,'bmi':23.0,'cycle_regular':False,'hirsutism':False,'skin_darkening':False,'pimples':False,'follicle_count_l':12,'follicle_count_r':11}, 'Non-androgenic'),
    ('Symptom-only no labs', {'age':30,'bmi':26.0,'cycle_regular':False,'hirsutism':True,'pimples':True,'skin_darkening':False}, 'Hyperandrogenic symptoms'),
    ('No flags expected', {
    'age': 35,
    'bmi': 28.0,
    'cycle_regular': False,
    'hirsutism': True,
    'skin_darkening': True,
    'pimples': True,
    'lh_miu_ml': 15,
    'amh_ng_ml': 8,
    'tsh_miu_l': 2.5,
    'follicle_count_l': 13,
    'follicle_count_r': 12
}, None),
]
for name, inputs, expected_keyword in equity_cases:
    r = route(inputs)
    flags = r['equity_flags']
    if expected_keyword:
        triggered = any(expected_keyword in f for f in flags)
        status = '✓' if triggered else '✗'
    else:
        status = '✓' if not flags else '✗'
    print(f"  {status} {name}: {len(flags)} flag(s) {'— ' + flags[0][:50] + '...' if flags else '— none'}")

# Test C: Adolescent track
print("\n[C] Adolescent track test")
adolescent = route({'age':18,'bmi':20.0,'cycle_regular':False,'hirsutism':True,'pimples':True,'skin_darkening':False})
print(f"  is_adolescent: {adolescent['is_adolescent']}")
print(f"  pathway name:  {adolescent['phenotype_name']}")
print(f"  first step:    {adolescent['pathway'][0]['action']}")

# Test 😧 No PCOS pathway
print("\n[D] No PCOS pathway test")
no_pcos = route({'age':32,'bmi':22.0,'cycle_regular':True,'hirsutism':False,'skin_darkening':False,'pimples':False,'lh_miu_ml':3.0,'amh_ng_ml':2.0,'follicle_count_l':3,'follicle_count_r':4})
print(f"  pcos_positive: {no_pcos['pcos_positive']}")
print(f"  pathway name:  {no_pcos['phenotype_name']}")
print(f"  summary:       {no_pcos['summary']}")

# Test E: Missing tests logic
print("\n[E] Missing tests — symptoms only input")
minimal = route({'age':27,'bmi':25.0,'cycle_regular':False,'hirsutism':True,'skin_darkening':False,'pimples':True})
print(f"  Missing tests flagged: {minimal['missing_tests']}")

print("\n" + "=" * 55)
print("All checks complete.")

