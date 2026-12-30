"""Shoulder-driven, two-link forward kinematics in screen coordinates."""
from math import sin, cos, radians
def advance(p,length,deg):
    t=radians(deg)
    return p[0]+length*sin(t),p[1]+length*cos(t)
def swing_arm(shoulder,upper,lower,angles,frame,lag=1.35,flex=-9):
    theta=angles(frame)
    elbow=advance(shoulder,upper,theta)
    beta=angles(frame-lag)*.89+flex
    wrist=advance(elbow,lower,beta)
    return elbow,wrist,beta,angles(frame-lag*1.55)*.60+flex
