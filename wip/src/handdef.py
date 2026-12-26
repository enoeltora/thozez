V=lambda *a:np.array(a,float)
def chain(m,ang,L,curl,rad):
    """m = MCP, ang = fan angle (deg, + = towards thumb), curl per joint (deg, away from the camera +y)"""
    a=np.radians(ang); p=[m]; c=0
    for l,cu in zip(L,curl):
        c+=np.radians(cu); d=V(np.sin(a)*np.cos(c),np.sin(c),np.cos(a)*np.cos(c)); p.append(p[-1]+d*l)
    return p,rad
F={"idx":chain(V(1.25,0,4.2),3,(2.0,1.25,.85),(0,2,3),(.66,.52,.46,.40)),
"mid":chain(V(.32,-.06,4.4),0,(2.15,1.35,.85),(34,52,38),(.66,.55,.47,.41)),
"rng":chain(V(-.58,-.02,4.12),-3,(2.0,1.3,.85),(42,56,40),(.62,.52,.45,.39)),
"pky":chain(V(-1.4,.06,3.6),-8,(1.55,.95,.75),(38,50,36),(.55,.45,.39,.34)),
"thb":([V(.75,.1,.9),V(2.0,-.05,2.2),V(2.72,-.05,3.35),V(3.0,-.02,4.2)],(.85,.6,.5,.42))}
W0=V(0,0,.2)
CARP={"idx":V(.55,0,1.0),"mid":V(.15,0,1.05),"rng":V(-.25,0,1.0),"pky":V(-.6,0,.9)}
