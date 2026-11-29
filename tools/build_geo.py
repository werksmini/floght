#!/usr/bin/env python3
"""Build compact basemap data for floght from Natural Earth + OurAirports.
Usage: build_geo.py <dir with downloaded geojson/csv> > geo.json
Lines are delta-encoded ints in 1/100 degree: [x0,y0,dx,dy,...]."""
import json, csv, sys, math, os
D = sys.argv[1]
def load(n): return json.load(open(os.path.join(D, n)))
def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); ax,ay=pts[a]; bx,by=pts[b]; dx,dy=bx-ax,by-ay; L=dx*dx+dy*dy
        md,mi=0,-1
        for i in range(a+1,b):
            px,py=pts[i]
            d=((px-ax)**2+(py-ay)**2) if L==0 else abs(dy*px-dx*py+bx*ay-by*ax)/math.sqrt(L)
            if d>md: md,mi=d,i
        if md>tol: keep[mi]=True; st+= [(a,mi),(mi,b)]
    return [p for p,k in zip(pts,keep) if k]
def lines(g):
    t=g['type']; c=g['coordinates']
    if t=='LineString': return [c]
    if t=='MultiLineString': return c
    if t=='Polygon': return c
    if t=='MultiPolygon': return [r for p in c for r in p]
    return []
def enc(pts):
    q=[(round(x*100),round(y*100)) for x,y in pts]
    out=[q[0][0],q[0][1]]; px,py=q[0]
    for x,y in q[1:]:
        if (x,y)!=(px,py): out+=[x-px,y-py]; px,py=x,y
    return out if len(out)>=4 else None
def layer(name, tol, pred=lambda p: True, minpts=2):
    res=[]
    for f in load(name)['features']:
        if not pred(f['properties']): continue
        for l in lines(f['geometry']):
            l=dp([(p[0],p[1]) for p in l],tol)
            if len(l)>=minpts:
                e=enc(l)
                if e: res.append(e)
    return res
geo={
 'coast':layer('ne_50m_coastline.json',0.008),
 'land':layer('ne_50m_land.json',0.02,minpts=4),
 'lakes':layer('ne_50m_lakes.json',0.012,minpts=4),
 'rivers':layer('ne_50m_rivers_lake_centerlines.json',0.012),
 'ranges':layer('regions.json',0.08,lambda p:p.get('FEATURECLA')=='Range/mtn',minpts=4),
 'borders':layer('ne_50m_admin_0_boundary_lines_land.json',0.03),
 'states':layer('ne_50m_admin_1_states_provinces_lines.json',0.04),
}
geo['rangeNames']=[[round(f['properties']['NAME'] and 0,0)] for f in []]
geo['peaks']=[[round(f['properties']['long_x'],2),round(f['properties']['lat_y'],2),f['properties']['name'],f['properties']['elevation']]
  for f in load('ne_10m_geography_regions_elevation_points.json')['features'] if f['properties'].get('elevation')]
rw={}
for r in csv.DictReader(open(os.path.join(D,'runways.csv'),encoding='utf-8')):
    if r['closed']=='1' or not r['length_ft']: continue
    try: ln=int(float(r['length_ft']))
    except: continue
    rw.setdefault(r['airport_ident'],[]).append((ln,f"{r['le_ident']}/{r['he_ident']}"))
ap=[]
for r in csv.DictReader(open(os.path.join(D,'airports.csv'),encoding='utf-8')):
    t=r['type']
    if t=='large_airport' or (t=='medium_airport' and r['scheduled_service']=='yes'):
        runs=sorted(rw.get(r['ident'],[]),reverse=True)[:4]
        wiki=r['wikipedia_link'].split('/wiki/')[-1] if '/wiki/' in r['wikipedia_link'] else ''
        try: el=int(float(r['elevation_ft']))
        except: el=None
        ap.append([round(float(r['longitude_deg']),3),round(float(r['latitude_deg']),3),r['iata_code'] or r['ident'],2 if t=='large_airport' else 1,r['ident'],r['name'],r['municipality'],r['iso_country'],el,wiki,[f"{n} {l}" for l,n in runs]])
geo['airports']=ap
# smaller fields (non-scheduled medium + small airports), loaded on demand
sm=[]
for r in csv.DictReader(open(os.path.join(D,'airports.csv'),encoding='utf-8')):
    t=r['type']
    if t=='small_airport' or (t=='medium_airport' and r['scheduled_service']!='yes'):
        runs=sorted(rw.get(r['ident'],[]),reverse=True)[:2]
        wiki=r['wikipedia_link'].split('/wiki/')[-1] if '/wiki/' in r['wikipedia_link'] else ''
        try: el=int(float(r['elevation_ft']))
        except: el=None
        code=r['iata_code'] or r['gps_code'] or r['local_code'] or r['ident']
        sm.append([round(float(r['longitude_deg']),4),round(float(r['latitude_deg']),4),code,1 if t=='medium_airport' else 0,r['ident'],r['name'],r['municipality'],r['iso_country'],el,wiki,[f"{n} {l}" for l,n in runs]])
if len(sys.argv)>3:
    import math
    os.makedirs(sys.argv[3],exist_ok=True);cells={}
    for x in sm: cells.setdefault(f"{math.floor(x[0]/10)}_{math.floor(x[1]/10)}",[]).append(x)
    for k,v in cells.items(): json.dump(v,open(os.path.join(sys.argv[3],k+".json"),"w"),separators=(",",":"),ensure_ascii=False)
    json.dump(sorted(cells),open(os.path.join(sys.argv[3],"index.json"),"w"))
cities=[]
for f in load('ne_10m_populated_places_simple.json')['features']:
    p=f['properties']
    if (p.get('pop_max') or 0)>=1:
        cities.append([round(p['longitude'],2),round(p['latitude'],2),p['nameascii'] or p['name'],p['pop_max']])
cities.sort(key=lambda c:-c[3])
geo['cities']=cities
del geo['rangeNames']
json.dump(geo,sys.stdout,separators=(',',':'),ensure_ascii=False)
# detail layer (loaded on demand when zoomed in): 10m land + lakes
if len(sys.argv)>2:
    det={'land':layer('ne_10m_land.json',0.004,minpts=4),'lakes':layer('ne_10m_lakes.json',0.004,minpts=4)}
    json.dump(det,open(sys.argv[2],'w'),separators=(',',':'))
