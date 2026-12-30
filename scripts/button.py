from foley import time,save,burst,band,np
t=time(1.1)
y=burst(t,0,.013)*band(len(t),800,3800)*.41
for start,hz in [(.045,854),(.42,683)]:
    y+=burst(t,start,.194)*(np.sin(2*np.pi*hz*t)+.24*np.sin(2*np.pi*hz*2.74*t))
save("bell",y*np.clip((1.1-t)*10,0,1))
