from foley import *
t=time(.36)
save('toggle',sum(burst(t,s,d)*(band(len(t),650,4900)+1.4*np.sin(t*f*6.283)) for s,d,f in [(0,.014,420),(.047,.027,240)]))
t=time(2.65)
save('glide',np.sin(np.pi*t/2.65)**1.6*(band(len(t),230,960)+.28*band(len(t),2200,6800)*(1+.35*np.sin(t*105))))
t=time(3.9)
save('air',np.sin(np.pi*t/3.9)**2*(band(len(t),1100,7300)*.28+band(len(t),130,360)))
