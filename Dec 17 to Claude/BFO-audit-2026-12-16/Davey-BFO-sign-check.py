"""Reproduce the sign checks for Davey et al., equations 5.6-5.9.
Python 3, standard library only. Distances in km, speeds in km/s, frequencies in Hz.
Inputs from Ashton et al., https://doi.org/10.1017/S037346331400068X
Tables 2, 4, 5 and 7. See also Holland, https://arxiv.org/pdf/1702.02432#page=3
The illustrative 18:40 test uses assumed geometry, not a reconstructed position.
"""
from math import sin, cos, radians, sqrt
C = 299792.458
UP, DOWN = 1646.6525e6, 3615.1525e6
GES = (-2368.8, 4881.1, -3342.0)
def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
def project(v,d):
    return dot(v,d)/sqrt(dot(d,d))
def position(lat, lon, height):
    phi, lam = map(radians, (lat,lon))
    e2 = 0.00669437999014
    N = 6378.137 / sqrt(1-e2*sin(phi)**2)
    return ((N+height)*cos(phi)*cos(lam), (N+height)*cos(phi)*sin(lam),
            (N*(1-e2)+height)*sin(phi))
def velocity(lat,lon,track,speed):
    phi,lam,t=map(radians,(lat,lon,track))
    north=(-sin(phi)*cos(lam),-sin(phi)*sin(lam),cos(phi))
    east=(-sin(lam),cos(lam),0)
    return tuple(speed*(cos(t)*n+sin(t)*e) for n,e in zip(north,east))
def printed(s,vs,a,va,sea,nominal):
    # Davey 5.7, 5.8, 5.9 respectively. Aircraft in level flight.
    return (UP/C*project(sub(vs,va),sub(s,a)),
            DOWN/C*project(vs,sub(s,GES)),
            UP/C*project(va,sub(sea,nominal)))
def totals(terms,fixed):
    up,down,comp=terms
    return fixed+comp+up+down, fixed+comp-up-down
s0=(18122.9,38080.,828.5)
vs0=(.00216,-.00107,.06390)
klia=(-1293.,6238.3,303.5)
nom=position(0,64.5,35788.12+422)
ground=printed(s0,vs0,klia,(0,0,0),klia,nom)
print('16:30 computed printed terms', ground, 'printed and corrected totals',totals(ground,150+29))
print('16:30 published rounded magnitudes',totals((6,85,0),150+29))
# This second test isolates the sign change with the same component magnitudes
# as Inmarsat. The authors report 129.7 Hz before rounding the inputs for print.
print('17:07 Table 7 true-track column, with printed vs corrected signs',totals((463.1,71.9,490.4),150+24.2))
# Approximate 18:40 satellite position by cubic Hermite interpolation between
# 18:25 and 19:40. Only position enters the north-minus-south difference.
u=15/75
s1=(18136.7,38071.8,1148.5)
s2=(18145.1,38067.,1206.3)
v1=(.00188,-.00117,.02690)
v2=(.00189,-.00092,-.00148)
s=tuple((2*u**3-3*u**2+1)*x+(u**3-2*u**2+u)*4500*v+
        (-2*u**3+3*u**2)*y+(u**3-u**2)*4500*w for x,y,v,w in zip(s1,s2,v1,v2))
def spread(lat,lon,height,knots):
    # Fixed location, instant and speed. Satellite motion and all additive
    # offsets cancel in the difference, so set them to zero.
    a=position(lat,lon,height)
    sea=position(lat,lon,0)
    def bfo(track):
        va=velocity(lat,lon,track,knots*1.852/3600)
        return totals(printed(s,(0,0,0),a,va,sea,nom),0)
    return sub(bfo(0),bfo(180))
for speed in (250,450,500):
    print('18:40 N minus S at 7 N, 95 E, 10 km, knots',speed,'printed vs corrected',spread(7,95,10,speed))
    for i,col in enumerate(zip(*(spread(lat,lon,h,speed) for lat in range(5,10) for lon in range(93,98) for h in (8,10,12)))):
        print(('printed','corrected')[i], 'range over 5-9 N, 93-97 E, 8/10/12 km',min(col),max(col))

# Algebra check: level motion with identical assumed and true geometry.
# The nominal satellite is fixed. Offsets and satellite Doppler are zero.
sea=position(7,95,0)
va=velocity(7,95,90,450*1.852/3600)
ideal=printed(nom,(0,0,0),sea,va,sea,nom)
print('Ideal compensation, printed and corrected totals',totals(ideal,0))
assert abs(totals(ideal,0)[1]) < 1e-9
assert abs(totals(ground,179)[1]-88)<0.5
assert abs(totals((463.1,71.9,490.4),174.2)[1]-129.7)<0.11
print('Fig 5.6, visual estimate for 250 knots due north, in sigma:',62/7)
