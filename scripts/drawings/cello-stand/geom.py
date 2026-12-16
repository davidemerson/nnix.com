import math
D = math.radians
A = 20.0                       # desk tilt from vertical, deg
sa, ca = math.sin(D(A)), math.cos(D(A))
t10 = math.tan(D(A/2))
u = (-sa, ca)                  # up the upper column (leans back, away from player)
n = (ca, sa)                   # normal toward the slab / player
PAD = 0.125                    # felt pad
LEG_BOT, LEG_TOP = PAD, PAD + 1.0
O_STRIP0, O_STRIP1 = 0.5, 0.625
O_SLAB0, O_SLAB1 = 0.625, 1.375
O_LIP1 = 2.375
S_SLAB0, S_SLAB1 = -1.0, 13.0  # slab bottom is 1" below the bend point, along the upper axis
S_LIPTOP = -0.25
S_TOP = 10.0                   # top of upper column incl. cap, on centerline from bend
STRIPS = (1.0, 9.0)            # strip centerlines (2" and 10" above slab bottom)
LIP_TOP_H = 36.0
# solve bend height so the lip top (front corner) is 36" above the floor
By = LIP_TOP_H - (O_LIP1*n[1] + S_LIPTOP*u[1])
B = (0.0, By)
def Q(o, s):
    return (B[0] + o*n[0] + s*u[0], B[1] + o*n[1] + s*u[1])
# legs
LEG_R = 12.0                   # hub center to tip, incl. cap
CAP = 0.125
PT = 0.5/math.tan(D(60))       # where leg sides start, from the point
c60, s60 = math.cos(D(60)), math.sin(D(60))
FRONT_TIP_X = LEG_R*c60 + 0.5*s60    # furthest toward player (side view)
FRONT_TIP_Z = LEG_R*s60 + 0.5*c60    # lateral half-width
# cut lengths
LOWER_FRONT = By + 0.5*t10 - LEG_TOP
LOWER_REAR = By - 0.5*t10 - LEG_TOP
UPPER_FRONT = (S_TOP - CAP) + 0.5*t10
UPPER_REAR = (S_TOP - CAP) - 0.5*t10
LEG_TUBE = LEG_R - CAP
LEG_FACE = LEG_TUBE - PT
TOP_OF_SLAB = Q(O_SLAB1, S_SLAB1)[1]
if __name__ == "__main__":
    from cad import frac
    print("By", By, frac(By, 64))
    print("lower", LOWER_FRONT, LOWER_REAR, frac(LOWER_FRONT), frac(LOWER_REAR))
    print("upper", UPPER_FRONT, UPPER_REAR, frac(UPPER_FRONT), frac(UPPER_REAR))
    print("leg", LEG_TUBE, LEG_FACE, frac(LEG_FACE))
    print("top", TOP_OF_SLAB, frac(TOP_OF_SLAB))
    print("front tip", FRONT_TIP_X, FRONT_TIP_Z, frac(2*FRONT_TIP_Z), frac(LEG_R+FRONT_TIP_X))
    print("slab back bottom", Q(O_SLAB0, S_SLAB0), "lip front bottom", Q(O_LIP1, S_SLAB0))
    print("col top", Q(0, S_TOP), "slab top back", Q(O_SLAB0,S_SLAB1))
    tube = LOWER_FRONT + UPPER_FRONT + 3*LEG_TUBE
    print("tube total", tube)
