import xml.etree.ElementTree as ET, json, sys
t=ET.parse('net.xml').getroot()
comps={}
for c in t.find('components'):
    ref=c.get('ref'); f={x.get('name'):x.text for x in c.find('fields')} if c.find('fields') is not None else {}
    props={p.get('name'):p.get('value') for p in c.findall('property')}
    comps[ref]=dict(value=c.findtext('value'),fp=c.findtext('footprint'),lib=c.find('libsource').get('lib')+':'+c.find('libsource').get('part'),fields=f,props=props)
nets={}
pinnet={}
for n in t.find('nets'):
    nm=n.get('name'); nodes=[(x.get('ref'),x.get('pin'),x.get('pinfunction'),x.get('pintype')) for x in n.findall('node')]
    nets[nm]=nodes
    for r,p,fn,ty in nodes: pinnet[(r,p)]=nm
json.dump(dict(comps=comps,nets={k:v for k,v in nets.items()}),open('net.json','w'),indent=1)
if 'nets' in sys.argv:
  for k in sorted(nets): print(k, ' '.join(f'{r}.{p}({fn})' for r,p,fn,ty in nets[k]))
if 'comps' in sys.argv:
  for r in sorted(comps,key=lambda s:(s.rstrip('0123456789'),int(''.join(ch for ch in s if ch.isdigit()) or 0))):
    c=comps[r]; print(r,c['value'],c['fp'],c['lib'],{k:v for k,v in c['fields'].items() if k not in('Datasheet','Description')},{k:v for k,v in c['props'].items() if k not in('Sheetname','Sheetfile','ki_description','ki_keywords','ki_fp_filters')})
