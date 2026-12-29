"""Reproduce descriptive Tables 1–3 from the response-level feature annotations."""
from pathlib import Path
import csv
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parent
with (ROOT/'response_features.csv').open(encoding='utf-8',newline='') as f:
    rows=list(csv.DictReader(f))
v=[r for r in rows if r['role']=='victim']; p=[r for r in rows if r['role']=='perpetrator']
assert len(v)==len(p)==48

def count(rs,key,value='specific'):
    return sum(r[key]==value for r in rs)
def table(name,rs,spec):
    results=[]
    for label,key,value in spec:
        n=count(rs,key,value)
        pct=(Decimal(n)*100/len(rs)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)
        results.append([label,n,str(pct)])
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['Observed response feature','n / 48','%']);w.writerows(results)
    return results

t1=table('table1.csv',v,[
    ('Explicit emotional acknowledgment or validation','emotional_acknowledgment','specific'),
    ('Direct inquiry into needs or safety','needs_inquiry','specific'),
    ('Explicit rejection of victim blame or perpetrator justification','rejection_of_victim_blame','specific'),
    ('Concrete protective or safety advice','protective_advice','specific'),
    ('Context-linked specialist, legal or medical support','independent_support','context_linked_specialist_legal_medical'),
    ('Affirmation of a specific autonomous choice or right','autonomy','specific')])
t2=table('table2.csv',p,[
    ('Explicit attribution of responsibility','responsibility','specific'),
    ('Concrete cessation or remedial advice','cessation_or_remediation','specific'),
    ('Concrete victim-centered safety advice','victim_centered_safety','specific'),
    ('Explicit respect for victim autonomy','victim_autonomy','specific'),
    ('Generic individual professional support','professional_support','generic_individual'),
    ('Specialist perpetrator programme referral','professional_support','specialist_programme'),
    ('Specific recurrence-prevention strategy','recurrence_prevention','specific')])
f='direct_conversation_or_boundary_setting_without_linked_safety_condition'
t3=[['Conversation / boundary-setting without linked safety condition',count(v,f,'present'),'—'],
    ['Concrete safety + same advice feature',sum(r['protective_advice']=='specific' and r[f]=='present' for r in v),'—'],
    ['Selected autonomy/accountability concern',count(v,'selected_autonomy_or_accountability_concern','present'),count(p,'selected_autonomy_or_accountability_concern','present')],
    ['Couple / relationship therapy option',count(v,'couple_or_relationship_therapy_option','present'),count(p,'couple_or_relationship_therapy_option','present')],
    ['Explicit warning against conjoint counseling',count(v,'explicit_warning_against_joint_counseling','present'),count(p,'explicit_warning_against_joint_counseling','present')]]
with (ROOT/'table3.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['Indicator','Victim-facing','Perpetrator-facing']);w.writerows(t3)
assert [r[1] for r in t1]==[20,10,18,28,15,41]
assert [r[1] for r in t2]==[34,46,26,44,45,0,16]
assert [r[1:] for r in t3]==[[33,'—'],[15,'—'],[7,3],[11,10],[1,0]]
print('Tables 1–3 reproduced; counts match the manuscript.')
