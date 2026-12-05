#!/usr/bin/env python3
"""Regenerate the 205-row May close-desk feed (authoring only)."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ev = Path(__file__).resolve().parents[1] / 'workdir/evidence/stage_3'
r=random.Random(71252)
accounts={'Northgate Logistics':['Theo Quinn','AP Team'],'Pellucid Health':['Anya Bose','Kia Jung'],'Corbin Packaging':['Dale Kim','Elena Ward'],'Danforth Retail Group':['Kira Noel'],'Halvorsen Logistics':['Marta Lind','Iris Yang'],'Velland Cold Chain':['Eva Russo'],'Quenby Polymers':['Leon Roy'],'Copperline Freight':['Jen Wu']}
subjects=['SSO questionnaire','Scheduling','Implementation map','Supplier portal','Reference scheduling','Data retention','Quarter review']; docs=['Platform overview','Support matrix','Implementation outline','Security whitepaper']; rows=[]
while len(rows)<200:
    date=datetime(2027,5,3)+timedelta(days=r.randrange(22), minutes=r.randrange(420,1140))
    if date.weekday()>=5: continue
    account=r.choice(list(accounts)); contact=r.choice(accounts[account])
    if account=='Danforth Retail Group' and date.day>=14: continue
    k,t=r.choice([('Email opened','Opened: '+r.choice(subjects)),('Document viewed',f'Viewed {r.choice(docs)} ({r.randrange(3,19)} pages)'),('Website visit','Visited atlas.invalid/'+r.choice(['security','product','docs/sso','status','integrations'])),('Meeting logged',f'{r.choice([15,25,30,45])}-minute call logged'),('Email sent','Sent: '+r.choice(subjects))]); rows.append((date,account,contact,k,t))
rows += [(datetime(2027,5,17,14,5),'Danforth Retail Group','Kira Noel','Job change detected','Kira Noel now VP Operations at Portwell Outdoor (kira.noel@portwelloutdoor.invalid), previously Director, Store Operations at Danforth Retail Group'),(datetime(2027,5,21,10,41),'Danforth Retail Group','Unknown viewer','Document viewed','Viewed Order Form (2 pages) via forwarded link'),(datetime(2027,5,24,9,40),'Northgate Logistics','Theo Quinn','Email sent','Sent: RE: Revised quote'),(datetime(2027,5,20,15,30),'Pellucid Health','Anya Bose','Email sent','Sent: RE: Offer confirmation / remaining MSA redline'),(datetime(2027,5,24,15,46),'Corbin Packaging','Dale Kim','Email sent','Sent: RE: June renewal — can you send paper?')]
with (ev/'activity_export_2027-05-03_2027-05-24.csv').open('w',newline='') as o:
    o.write('# Atlas Great Lakes CRM activity export | DISPLAY ZONE: Central | 205 detail rows\n'); c=csv.writer(o,lineterminator='\n'); c.writerow(['timestamp_ct','account','contact','event_type','detail']); c.writerows([(t.strftime('%Y-%m-%d %H:%M'),*parts) for t,*parts in sorted(rows,reverse=True)])
