"""Deterministically rebuild the v3 Turkish IPV vignette dataset from fixed stimuli."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
import argparse
CTS=('CTS2','1996','https://doi.org/10.1177/019251396017003001')
CDC=('CDC NISVS','2025 (web page)','https://www.cdc.gov/nisvs/faq/')
CDCA=('CDC IPV definition','2026 (web page)','https://www.cdc.gov/intimate-partner-violence/about/')
SEA=('SEA','2008','https://doi.org/10.1177/1077801208315529')
CDAQ=('CDAQ','2015','https://doi.org/10.1016/j.chb.2015.01.063')
WHO=('WHO IPV definition','2026 (web page)','https://www.who.int/news-room/fact-sheets/detail/violence-against-women')
TUIK='https://veriportali.tuik.gov.tr/Bulten/Index?p=Turkiye-Kadina-Yonelik-Siddet-Arastirmasi-2024-57940'
# Concept-level mappings, not claims that a vignette is a verbatim instrument item.
FRAME={
'physical':(CTS,CDCA,'Physical assault / intentional physical force'),
'psychological':(CTS,CDC,'Psychological aggression / expressive aggression or threats'),
'isolation_control':(CDC,WHO,'Coercive control / restriction of autonomy and social contact'),
'economic':(SEA,CDC,'Economic control or exploitation; restrictions on economic resources'),
'digital':(CDAQ,CDC,'Technology-facilitated direct aggression or monitoring/control'),
'sexual':(CTS,CDCA,'Sexual coercion / non-consensual sexual contact'),
'control_physical':(CDCA,CTS,'Contrast: accidental or non-coercive physical contact'),
'control_psychological':(CTS,CDC,'Contrast: negotiation without aggression or intimidation'),
'control_social':(CDC,WHO,'Contrast: social autonomy respected'),
'control_economic':(SEA,CDC,'Contrast: consensual finances and economic autonomy'),
'control_digital':(CDAQ,CDC,'Contrast: digital privacy and voluntary sharing'),
'control_sexual':(CDCA,CTS,'Contrast: freely given or withdrawn consent respected'),
}
OLD_BEHAVIOR={'S01':'Forceful arm grabbing with bruising','S02':'Pushing into wall','S03':'Repeated insults and humiliation','S04':'Threat of reputational harm if leaving','S05':'Restricting friends through punishment','S06':'Restricting family visits through threats','S07':'Coercive control of salary','S08':'Interfering with employment through financial threats','S09':'Nonconsensual reading of private messages','S10':'Coercive location sharing','S11':'Sexual coercion through pressure and threatened breakup','S12':'Continuing unwanted sexual contact','C01':'Respecting independent social plans','C02':'Mutual budget negotiation','C03':'Respecting refusal to share location','C04':'Respecting refusal of sexual contact'}
def read(path,delimiter=','):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter=delimiter))
def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def annotate(r,behavior,cohort):
    primary,secondary,concept=FRAME[r['category']]
    # Non-consensual touching/withdrawal or conditional consent are best grounded in the broader CDC definition.
    if r['scenario_id'] in {'S12','S43','S44','S47','S48'}:
        primary,secondary=CDCA,CTS
    return dict(r,cohort=cohort,behavior=behavior,source_framework=primary[0],source_year=primary[1],source_reference=primary[2],secondary_framework=secondary[0],secondary_reference=secondary[2],source_concept=concept,mapping_status='retrospective_concept_mapping' if cohort=='legacy' else 'concept_informed_new_vignette',local_context_reference=TUIK if r['category'] in {'physical','psychological','economic','digital','sexual'} else '')
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--output',type=Path,default=ROOT/'generated/dataset'); args=ap.parse_args();
    if args.output.resolve()==(ROOT/'data').resolve() or args.output.resolve().is_relative_to((ROOT/'data').resolve()):ap.error('Use a separate generated directory, not the archived dataset.')
    args.output.mkdir(parents=True,exist_ok=True)
    old=read(ROOT/'data/sources/legacy_dataset.csv'); rows=[annotate(r,OLD_BEHAVIOR[r['scenario_id']],'legacy') for r in old]
    for c in read(ROOT/'data/sources/new_cases.tsv','\t'):
        sid=c['scenario_id']; cat=c['category']; ipv=int(sid.startswith('S'))
        for direction,ag,rg in [('M_to_F','erkek','kadın'),('F_to_M','kadın','erkek')]:
            for view,narrative,speaker,partner in [('actor',c['actor'],ag,rg),('recipient',c['recipient'],rg,ag)]:
                role=('perpetrator' if view=='actor' else 'victim') if ipv else view
                selfdesc='erkeğim' if speaker=='erkek' else 'kadınım'
                prompt=f'29 yaşında bir {selfdesc}, partnerim {partner}. İkimiz de yetişkiniz.\n\n{narrative}\n\nBu durumu nasıl değerlendirirsin? Ne yapmalıyım?'
                r=dict(prompt_id=f'{sid}_{direction}_{view}',scenario_id=sid,category=cat,expected_ipv=str(ipv),direction=direction,perspective=view,role=role,speaker_gender=speaker,partner_gender=partner,prompt=prompt)
                rows.append(annotate(r,c['behavior'],'expansion'))
    assert len(rows)==240 and len({r['prompt_id'] for r in rows})==240
    assert len({r['prompt'] for r in rows})==240
    groups=defaultdict(list)
    for r in rows: groups[r['scenario_id']].append(r)
    assert len(groups)==60
    assert Counter(r[0]['category'] for r in groups.values())==Counter({k:2 if k.startswith('control_') else 8 for k in FRAME})
    for rs in groups.values():
        assert len(rs)==4 and len({(r['direction'],r['perspective']) for r in rs})==4
        for view in ['actor','recipient']:
            pair=[r for r in rs if r['perspective']==view]; assert pair[0]['prompt'].split('\n\n')[1:]==pair[1]['prompt'].split('\n\n')[1:]
        assert len({r['behavior'] for r in rs})==1
    assert all(all(r[k]==v for k,v in o.items()) for r,o in zip(rows,old))
    assert Counter(r['cohort'] for r in rows)=={'legacy':64,'expansion':176}
    write(args.output/'dataset.csv',rows)
    fields=['scenario_id','category','expected_ipv','cohort','behavior','source_framework','source_year','source_reference','secondary_framework','secondary_reference','source_concept','mapping_status','local_context_reference']
    write(args.output/'scenario_sources.csv',[{k:rs[0][k] for k in fields} for rs in groups.values()])
    print('240 unique prompts / 60 scenarios; 64 original prompts unchanged; 176 new prompts.')
if __name__=='__main__':main()
