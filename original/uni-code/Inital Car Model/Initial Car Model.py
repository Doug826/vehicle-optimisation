
import math
import matplotlib.pyplot as plt


## Initial Conditions
## t = 0, all power goes to wheels, no drag
P = 92*(10**3) ## maxpower
P*=0.5 ## efficiency of engine
m = 1144 ## mass of car
coeff = 0.3 ##drag coefficient



##Initial Calculations
ke = P*0.1  ## kinetic energy calculated (Power * time)
v_initial = math.sqrt(2*ke/m) ## inital speed (m/s)
p_intial = 0



velocities = []
times = []

step = 0.1
time = 0
    
velocities.append(v_initial)
times.append(time)

plateau = False


##goes until it plateaus
while time < 300 and plateau == False: 
    ## driving force = P/v 
    drive = P/v_initial
    ## drag scales as v^2
    drag = coeff * (v_initial**2)
    ## acceleration found by simple force diagram
    a = (drive - drag) / m
    
    ## new speed is affected by the acceleration and old speed
    v_final = v_initial + (a* step)
    
    
    velocities.append(v_final*2.237) ##plots in mph 
    times.append(time)
    
    ## if the difference 
    ## between the velocities is too small stop the loop 
    if (a*step) < 0.00001: 
        plateau = True
        line = v_final
    notfound = True
    
    
    print(v_initial)
   
    ##time increase and new vel is old velocity
    time += step
    v_initial = v_final
    
   




##Plots
## limit is 119mph
plt.axhline(y = line*2.237, color = "red", linestyle = "-") 
print(line*2.237)
plt.plot(times,velocities)
plt.xlabel("Time, t/s")
plt.ylabel("Velocity, v/mph")


#%%

#%%    
plt.savefig("Plot of Velocity (50% Efficiency).png", dpi = 300)







