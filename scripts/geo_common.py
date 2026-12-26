import json
from shapely.geometry import shape, Point, Polygon, MultiPolygon
from shapely.ops import unary_union, transform
from pyproj import Transformer
T_ll2tm=Transformer.from_crs(4326,3826,always_xy=True).transform
T_tm2ll=Transformer.from_crs(3826,4326,always_xy=True).transform
def towns(path='/home/claude/work/npm/node_modules/taiwan-atlas/towns-10t.json',county='高雄市',obj='towns'):
    t=json.load(open(path)); sc,tr=t['transform']['scale'],t['transform']['translate']
    arcs=[]
    for a in t['arcs']:
        x=y=0; pts=[]
        for p in a:
            x+=p[0]; y+=p[1]; pts.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
        arcs.append(pts)
    def ring(ix):
        out=[]
        for i in ix:
            a=arcs[i] if i>=0 else arcs[~i][::-1]
            out+=a if not out else a[1:]
        return out
    res={}
    for g in t['objects'][obj]['geometries']:
        p=g['properties']
        if p.get('COUNTYNAME')!=county: continue
        if g['type']=='Polygon': geom=Polygon(ring(g['arcs'][0]),[ring(r) for r in g['arcs'][1:]])
        elif g['type']=='MultiPolygon': geom=MultiPolygon([Polygon(ring(q[0]),[ring(r) for r in q[1:]]) for q in g['arcs']])
        else: continue
        res[p.get('VILLNAME') and (p['TOWNNAME'],p['VILLNAME']) or p['TOWNNAME']]=geom.buffer(0)
    return res
