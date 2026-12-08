import math
import numpy as np
import matplotlib.pyplot as plt

## Initial Conditions
## t = 0, all power goes to wheels, no drag
P = 92*(10**3) ## maxpower
P*=0.5 ## efficiency of engine
m = 1144 ## mass of car
coeff = 0.321 ##drag coefficient
roll_coeff = 0.012 ##rolling resistance coefficient


##Initial Calculations
ke = P*0.1  ## kinetic energy calculated (Power * time)
v_initial = math.sqrt(2*ke/m) ## inital speed (m/s)
p_initial = 0 ##position
g = 9.81 


velocities = []
times = []
positions = []


step = 0.1
time = 0
    
velocities.append(v_initial)
times.append(time)





def terraChoice(choice):
    """
    function that allows you to choose what gradient you would like

    
    input: 
        choice - the choice of terrain the car model will go over
            1 - flat surface: no change in gradient
            2 - constant downhill surface
            3 - constant uphill surface
            4 - flat --> uphill --> downhill --> flat 
            
    output: 
        terrain - the terrain chosen (each terrain index corresponds to 10m
                                      in the model) 
    

    """
    chosen_gradient = 0.1
    if choice == "1": ## flat
        terrain = [0]*10**4
    elif choice == "2":## constant downhill slope
        terrain = [-chosen_gradient]*10**4
    elif choice == "3":
        terrain = [chosen_gradient]*10**4 ## constant uphill slope
    elif choice == "4": ## changing slope
        terrain = [0]*10**4
        for i in range(10**3):
            if i >= 250 and i < 500:
                terrain[i] = chosen_gradient
            elif i >= 500 and i < 750:
                terrain[i] = -chosen_gradient
    return terrain   



def contUpdate(p_initial):
    """
    function that updates the contribution of weight at a given position 
    in the terrain array
    
    inputs:
        p_initial - the current position of the vehicle
    outputs: 
        mass_x - the contribution of weight on the car down the slope
        positions - the array keeping track of the position of the car 
                    over time
    
    """
    
    
    terra_pos = math.ceil(p_initial // 10) 
    
    ## returns float because p_inital is float
    ## round p_inital 
    positions.append(terra_pos*10)
    if terrain[terra_pos] != 0:
        angle = math.atan(terrain[terra_pos])
        ## contribution is subtracted (negative uphill)
        ## (positive downhill)
        mass_x = m*g*math.sin(angle) 
        normal =  m*g*math.cos(angle) 
        ##goes until it plateaus
    else:
        ## no force of gravity affecting the acceleration of the car
        ## therefore contribution == 0
        mass_x= 0
        normal = m*g
    return mass_x, positions, normal




print(help(terraChoice))

## CHOOSE YOUR TERRAIN HERE
terrain = terraChoice(input())

mass_x = contUpdate(p_initial)[0]

while time < 400: 
    
    ## driving force = P/v 
    drive = P/v_initial
    ## drag scales as v^2
    drag = coeff * (v_initial**2)
    
    normal = contUpdate(p_initial)[2]
    ## rolling resistance
    roll = roll_coeff * normal
    
    ## acceleration found by simple force diagram
    a = (drive - drag - mass_x - roll) / m
    
    # new position calculation
    p_new = p_initial + (v_initial * step)
    
    ## new speed is affected by the acceleration and old speed
    v_final = v_initial + (a* step)
    
    mass_x = contUpdate(p_new)[0]
    
    
    
    velocities.append(v_final*2.237) ##plots in mph 

    times.append(time)
    
   
    ##time increase, new vel is old velocity, new pos is old pos
    time += step
    v_initial = v_final
    p_initial = p_new
    
 
##Plots

plt.figure(1)

plt.plot(times,velocities)
plt.xlabel("Time, t/s")
plt.ylabel("Velocity, v/mph") 

#plt.figure(2)
#positions = contUpdate(p_initial)[1]
#o = 1
#y_pos = 0
#y_positions = []
#while o < (len(positions)-1):
   
    #y_pos += terrain[o] * abs(positions[o+1]-positions[o])
    #o += 1
    #y_positions.append(y_pos)

#plt.plot(times,y_positions)

#plt.xlabel("Time, t/s")
#plt.ylabel("Position, x/m")

print("The top speed achieved in the model: {:.2f}mph ".format(max(velocities)))
##0to60mph time
j = len(velocities)-1
while velocities[j]  > 60:
    j -= 1
ans = times[j]
print("0-60 in {:.2f}s".format(ans))
#%%    








