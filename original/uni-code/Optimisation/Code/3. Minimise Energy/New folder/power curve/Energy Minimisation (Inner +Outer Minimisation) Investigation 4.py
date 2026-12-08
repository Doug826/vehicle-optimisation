import math  
import numpy as np 
import matplotlib.pyplot as plt  
from matplotlib.widgets import Slider, Button 
from scipy.optimize import minimize, OptimizeResult, basinhopping
import time as tim
import math

# Initial Conditions 
mass = 1144  # mass of car 
dragCoeff = 0.321  # drag coefficient 
dens = 1.225  # air density 
frontalArea = 1.9  # m^2 
rollCoeff = 0.012  # rolling resistance coefficient 
g = 9.81 
rollResis = rollCoeff * g * mass 
p_initial = 0 
  
rimDiam = 0.4064  # 16 inch diameter rims 
sidewallHeight = 0.1072  # meters 
tireDiam = sidewallHeight * 2 + rimDiam 
tireCirc = np.pi * tireDiam 
  
gearRatio = np.array([3.417, 1.958, 1.276, 0.943, 0.757, 0.634]) 
gear = 1 
finalDrive = 3.941 
  
  
engineRPM2 = np.arange(1000, 6600, 100) 
  
# power and torque arrays with actual values 
power = np.array([12.5, 15.6, 18.7, 21.8, 24.9, 26.7, 28.5, 30.3, 32, 33.8, 35.6, 37.4, 
                  39.2, 40.9, 42.7, 44.5, 46.3, 48.1, 49.8, 51.6, 53.4, 55.2, 57, 
                  58.7, 60.5, 62.3, 64.1, 65.9, 67.7, 69.4, 71.2, 73, 74.8, 76.6, 
                  78.3, 80.1, 81.8, 83.5, 85, 86.4, 87.7, 88.8, 89.8, 90.6, 91.3, 
                  91.9, 92, 92, 92, 92, 92, 91.6, 90.5, 88.7, 86.1, 82.8]) 
  
engineTorque = np.array([119, 135.2, 148.8, 160.2, 170, 170, 170, 170, 170, 170, 170, 170, 170, 
                         170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 
                         170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 169.9, 169.6, 
                         169.1, 168.3, 167.4, 166.2, 164.9, 163.3, 161.5, 159.5, 156.9, 
                         154.1, 151.5, 148.9, 146.4, 143.4, 139.4, 134.4, 128.5, 121.6]) 

def efficCurve(RPM):
    a = -2.3*10**-8
    b = 2.4*10**-4
    c = 0.19
    effic = a*RPM**2 + b*RPM + c
    
    return max(effic, 0)


distance = 1000
target_time = 75
stopSimulation = False 
RPMCounter = 0 
velocity = 0  # m/s 
time = 0 
timestep = 0.05 
gear = 1  # Start in 1st gear 
taken_time = None 
energyConsump = 0

def throttlecallback(intermediate_result: OptimizeResult):


    current_x = intermediate_result.x  # current parameter values (e.g., throttle input)
    current_fun = intermediate_result.fun  # current objective function value (e.g., taken_time)
    
    # Print or log the intermediate results (or perform any other action)
    print("Current throttle: {0} | Taken time: {1}".format(current_x, current_fun))
 
def energieCallback(intermediate_result: OptimizeResult):
  
    current_x = intermediate_result.x  # current parameter values (e.g., throttle input)
    current_fun = intermediate_result.fun  # current objective function value (e.g., taken_time)
    
    # Print or log the intermediate results (or perform any other action)
    print("Current throttle ratios: {0} | Energy {1}".format(current_x, current_fun))
 
    
 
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
                                   in the model)""" 
   
    terra_distance = 100
    if choice == "1": ## flat 
        terrain = [0]*terra_distance
        title = "Flat" 
    elif choice == "2":## constant downhill slope 
        terrain = [-0.083]*terra_distance
        title = "Velocity-Time over downhill surface" 
    elif choice == "3": 
        terrain = [0.083]*terra_distance ## constant uphill slope 
        title = "Velocity-Time over uphill surface" 
    elif choice == "4": ## changing slope 
        terrain = [0]*terra_distance
        title = "Uphill" 
        for i in range(terra_distance): 
            if i >= terra_distance//4 and i < terra_distance//2: 
                terrain[i] = 0.083 
    elif choice == "5": ## changing slope 
        terrain = [0]*terra_distance
        title = "Downhill" 
        for i in range(terra_distance): 
            if i >= terra_distance//4 and i < terra_distance//2: 
                terrain[i] = -0.083 
           
    return terrain, title    
 
 
 
def contUpdate(p_initial): 
    global terra_pos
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
    
    if terrain[terra_pos] != 0: 
        angle = math.atan(terrain[terra_pos]) 
        ## contribution is subtracted (negative uphill) 
        ## (positive downhill) 
        mass_x = mass*g*math.sin(angle)  
        normal =  mass*g*math.cos(angle)  
        ##goes until it plateaus 
    else: 
        ## no force of gravity affecting the acceleration of the car 
        ## therefore contribution == 0 
        mass_x= 0 
        normal = mass*g 
    return mass_x, arrPositions, normal 





 
  
arrPositions = [] 
arrTimes = []  
arrTruePos = [] 
arrVelocities = [] 
arrEngineRPM = [] 
arrWheelForce = [] 
arrDragForce = [] 
arrAccel = [] 
arrRPMCounter = [] 
takenTimes = []
throttleInputs = []
energyUsage = []
cycle = 0
switchtime = []
force = []


#def closeCallback(event): 
    #global stopSimulation 
    #stopSimulation = True  # stop the simulation 
    #plt.close('all')  # close GUI  
  
def simulateInner(throttle1): 
    
    global arrTimes, velocity, time, gear, stopSimulation, p_initial, taken_time
    global rollResis, energyConsump, arrVelocities
    global efficiency, engineRPM, energyConsump, throttleInput, arrTruePos, force
    global gear_timechanges, gear_poschanges
    switchtime = []
    force = []


    arrTimes = [] 
    arrVelocities = []
    arrTruePos = [] 
    gear_timechanges = []
    gear_poschanges = []
    ## Wipes the arrays for each iteration
    ## The arrays are here as they can get quite large, 
    ## which may slow the code down
    
    stopSimulation = False
    RPMCounter = 0
    velocity = 0  # m/s
    time = 0
    gear = 1  # Start in 1st gear
    taken_time = None
    p_initial = 0 
    energyConsump = 0
    throttle1 = throttle1
    const_speed = False
    region = 1
   
    
    while not stopSimulation:  # run until stopped 
        ## Throttle Input Choice
        ## This picks the throttle input based on how far of the journey 
        ## the car has completed
       
        ## have to unpack the value in the bracket and assign them to variables
    
        ## Divides the distance into N chunks for the N throttles (check)
        ## compares check to the current position (p_initial)
        ## calculates the relative position for an index in the throttle array
        
        
        ## Has the issue where the throttles switch way too early
        ## Can check with a position time plot
        
        
        check = distance // throttle_num
        
        relative_pos = int(p_initial // check)
    
            
        if relative_pos >= len(ratio_guess):
            relative_pos = throttle_num - 1

        ## assigns the throttle input to throttle dependent on the position
        if relative_pos == 0:
           
            throttleInput = float(throttle1)
           
        else:
            throttleInput = float(ratio_guess[relative_pos-1]* throttle1)
        
        if velocity*2.24 >= 35 and region < 6 and (region % 2):
            throttleInput = 1
            region += 1
            print(velocity*2.24, region, "hi")
            
            
        if velocity *2.24 < 30 and (region > 1 and region < 6) and (region%2 == 0):
            throttleInput = 100
            region += 1
            print(velocity*2.24, region, "bye")
      
    
        wheelRPM = velocity * 60 / tireCirc  # m/s 
        
        engineRPM = round(wheelRPM * gearRatio[gear-1] * finalDrive, -2) 
        #arrEngineRPM.append(engineRPM) 
     
         
        RPMCounter = int(engineRPM / 100)  # for indexing 
        RPMCounter = max(RPMCounter - 10, 0)  # ensure valid index 
        #arrRPMCounter.append(RPMCounter) 
        
        #throttleInput = throttleSlider.val  # get current throttle input 
        throttleValue = (throttleInput / 100) 
        efficiency = efficCurve(engineRPM) * throttleValue  # calculate efficiency based on throttle 
        
        ## driving force 
        wheelForce = engineTorque[RPMCounter] * efficiency * gearRatio[gear-1] * finalDrive / (tireDiam / 2) 
        
        
        normalForce = contUpdate(p_initial)[2] 
        rollResis = rollCoeff * normalForce 
        mass_x = contUpdate(p_initial)[0] 
        
        dragForce = (0.5 * 1.225* dragCoeff * frontalArea * (velocity**2)) + rollResis + mass_x 
        
        netForce = wheelForce - dragForce  ## force diagram 
      
        accel = netForce/mass 
         
        deltaV = accel * timestep 
        
        deltaD = (velocity*timestep) 
        p_initial += deltaD
        deltaE = deltaD * wheelForce  # to trace energy consumption for fuel usage
        energyConsump += deltaE
        
        velocity += deltaV 
        ## Stops the simulation if the velocity is negative
        ## will cause a continuous loop otherwise
        if velocity < 0:
            stopSimulation = True
            
            return 10**9
        arrVelocities.append(velocity*2.24)  
        arrTimes.append(time)# convert to mph 
        arrTruePos.append(p_initial)
        force.append(wheelForce)
        time += timestep 
        old_gear = gear
        if engineRPM >= 6400: 
            if gear < 6: 
                gear += 1 
        if engineRPM < 1000 and gear > 1:
            gear -= 1

      
        if gear != old_gear:
            gear_timechanges.append(time)
            gear_poschanges.append(p_initial)
         
    
        if p_initial >= distance:
            taken_time = abs(time - target_time)
            
            
            stopSimulation = True 
           
            return taken_time ## REQUIRED FOR THE MINIMISE FUNCTION TO WORK
      
def simulateOuter(ratios):
    global distance, target_time, throttle_ratios, throttle_results, cycle, energyConsump
    global min_throttle_1, ratio_guess, ans
    # Target Distance with Times (Arbitrary) 
    
    ratio_guess = ratios

    
    ## Minimise Function, basinhopping is similar to the regular function
    ## but achieves to find the global minimum by stepping in a random direction
    ## avoids getting stuck in local minima
    
    ## Finds t1 using the Nelder-Mead function and evaluating the time taken for
    ## each guess, from left to right, the function, the value 
    ## we're changing (the throttles), the method used: (nelder-mead),
    ## nitersuccess is the number of iterations in a row where if theyre the 
    ## same, the iterations will stop
    ## niter - max no of iterations
    ## stepsize is the max random step size the optimiser can step in a random
    ## direction
    bounds = [(0, 100)] 
    
  
    result = basinhopping(simulateInner, first_throttle, 
                          minimizer_kwargs={"method":"nelder-mead", "bounds": bounds}, 
                          niter_success=5, niter=10,interval=2,
                          stepsize= 20)
   
    
    
    ## uses the optimal throttle
    min_throttle_1 = result.x[0]
    print(min_throttle_1)
    
    throttle_results = []
    throttle_results.append(min_throttle_1)
   
    for ratio in ratios:
        throttle_results.append(ratio*min_throttle_1)
    
    val  = 1
   
    for throttle in throttle_results:
        if throttle > 100 or throttle < 1:
            energyConsump = 10**20
       
            return energyConsump
            break
        elif val == throttle_num:
            throttle_ratios = ratios
            simulateInner(min_throttle_1)
            if lowest_energy > energyConsump:
                ans = throttle_results
        
            return energyConsump
 
        val += 1
        
## CHOOSE YOUR TERRAIN HERE 

 

arrPositions = [] 
arrTimes = []  
arrTruePos = [] 
arrVelocities = [] 
arrEngineRPM = [] 
arrWheelForce = [] 
arrDragForce = [] 
arrAccel = [] 
arrRPMCounter = [] 
takenTimes = []
throttleInputs = []
energyUsage = []
cycle = 0
switchtime = []
force = []
terrain, title = terraChoice("1") 



## N throttles
throttle_num = 5
distance = 1000
target_time = 75
## using basin hopping twice takes a long time
## Constant 50%
#%%
bounds = [(0.01,100)]*(throttle_num - 1)
first_throttle = [ 21.77734375]
throttle_ratios = [0.08115379,0.04979308,0.04644368,0.13403645]

#throttle_ratios = [0.02] * (throttle_num - 1)
lowest_energy = 10**20
energies = basinhopping(simulateOuter, throttle_ratios, 
                      minimizer_kwargs={"method":"nelder-mead", "callback":energieCallback, "bounds": bounds},
                    niter_success=2, niter=25, disp=True,interval=5,
                 stepsize= 5, T = 0.01)
print(ans)   

#%%
    


bounds = [(0.01, 100)] * (throttle_num - 1)

## Guess for the intial throttle

## Constant 50%
first_throttle = [50]
throttle_ratios = [1] * (throttle_num - 1)
energies1 = minimize(simulateOuter, throttle_ratios, 
                      method ="nelder-mead", callback=energieCallback, options={"maxiter":75},
                      bounds= bounds)
throttles1 = throttle_results
times1 = arrTimes
pos1 = arrTruePos
vel1 = arrVelocities
print(pos1[-1])


print("he1")
#%%
## Fast then slow
first_throttle = [75]
throttle_ratios = [0.1] * (throttle_num - 1)
energies2 = minimize(simulateOuter, throttle_ratios,
                     method ="nelder-mead", options={"maxiter":75} ,
                     bounds= bounds)

throttles2 = throttle_results
times2 = arrTimes
pos2 = arrTruePos
vel2 = arrVelocities
#%%
print(pos2[-1])
print("he2")
## slow then fast
first_throttle = [20]
throttle_ratios = [4] * (throttle_num - 1)
energies3 = minimize(simulateOuter, throttle_ratios,
                     method ="nelder-mead", options={"maxiter":75} ,
                     bounds= bounds)
throttles3 = throttle_results
times3 = arrTimes
pos3 = arrTruePos
vel3 = arrVelocities
print(pos3[-1])
print("he3")
## fast then slow (switch half way)
first_throttle = [80]
throttle_ratios = [0.3, 1.2, 0.2, 0.8, 0.3, 1, 0.3, 1.2, 0.1, 0.95, 1.2, 0.2, 0.8, 0.3, 1, 0.3, 1.2, 0.1, 0.95] 
energies4 = minimize(simulateOuter, throttle_ratios,
                     method ="nelder-mead", options={"maxiter":75} ,
                     bounds= bounds)
throttles4 = throttle_results
times4 = arrTimes
pos4 = arrTruePos
vel4 = arrVelocities
print(pos4[-1])
print("he4")
##slow then fast (switch half way)
first_throttle = [20]
throttle_ratios = [4, 4, 1, 1.2, 2, 0.1, 0.5, 5, 1, 0.5, 4, 4, 1, 1.2, 2, 0.1, 0.5, 5, 1]
energies5 = minimize(simulateOuter, throttle_ratios,
                     method ="nelder-mead", options={"maxiter":75} ,
                     bounds= bounds)
print("he5")

throttles5 = throttle_results
times5 = arrTimes
pos5 = arrTruePos
vel5 = arrVelocities
print(pos5[-1])
#%%
print(energies1.fun, energies2.fun, energies3.fun, energies4.fun)

#%%
arrTimes = times2
arrVelocities = vel2
arrTruePos = pos2
print("The minimal energy is found to be: {0:.2f}J".format(energies2.fun))
#%%
print(*ans)
#%%
ans = throttle_results
first_throttle =  ans[0]
ratio_guess = []
throttles = ans[1:]
for throttle in throttles:
    ratio_guess.append(throttle/first_throttle)


simulateInner(first_throttle)
print(energyConsump)
plt.figure(4)
plt.plot(arrTimes, arrVelocities)
plt.xlabel("Times/$s$")
plt.ylabel("Velocity/$mph$")
for i in range(len(gear_timechanges)):
    plt.axvline(gear_timechanges[i], linestyle = "dashed", color = "k")

throttle_results = []
throttle_results.append(first_throttle)

for ratio in ratio_guess:
    throttle_results.append(ratio*first_throttle)
print(throttle_results)
plt.figure(5)
x_val = np.arange(0, distance, distance//throttle_num)
plt.bar(x_val, throttle_results, width = distance//throttle_num, align = "edge")
plt.xlabel("Postion/$m$")
plt.ylabel("Throttle Percentage")

plt.figure(6)
plt.plot(arrTruePos, arrVelocities)
plt.xlabel("Position/$m$")
plt.ylabel("Velocity/$mph$")
for i in range(len(gear_poschanges)):
    plt.axvline(gear_poschanges[i], linestyle = "dashed", color = "k")

#%%
print(*throttle_results)
#%% TESTING

arrPositions = [] 
arrTimes = []  
arrTruePos = [] 
arrVelocities = [] 
arrEngineRPM = [] 
arrWheelForce = [] 
arrDragForce = [] 
arrAccel = [] 
arrRPMCounter = [] 
takenTimes = []
throttleInputs = []
energyUsage = []
cycle = 0
switchtime = []
force = []


distance = 3000
terrain, title = terraChoice("1") 
 
target_time = 75
throttle_num = 1
throttle_ratios = [0.2] * (throttle_num - 1)
simulateInner(100)
print(energyConsump)

plt.figure(1)
plt.plot(arrTimes, arrVelocities)
plt.xlabel("Times/$s$")
plt.ylabel("Velocity/$mph$")

plt.axhline(60, linestyle = "dashed", color = "red")

plt.figure(2)
plt.axhline(60, linestyle = "dashed", color = "red")
plt.plot(arrTruePos, arrVelocities)
plt.xlabel("Position/$m$")
plt.ylabel("Velocity/$mph$")
m = 0
for v in arrVelocities:
    if v >= 60:
           
        break
    m += 1
plt.axvline(arrTruePos[m], linestyle = "dashed", color = "black")

plt.figure(1)
plt.axvline(arrTimes[m], linestyle = "dashed", color = "black")
print(max(arrVelocities))
#%%
throttle_num = 1
terrain, title = terraChoice("1") 
target_time = 75
distance = 1000
first_throttle = 50
bounds = [(1, 100)] 
ratio_guess = []

result = basinhopping(simulateInner, first_throttle, 
                      minimizer_kwargs={"method":"nelder-mead", "bounds": bounds}, 
                      niter_success=10, niter=50,interval=2,
                      stepsize= 20)
#%%
print(result.x[0])
simulateInner(result.x[0])
print(energyConsump)

plt.plot(arrTruePos, arrVelocities)
plt.xlabel("Position/$m$")
plt.ylabel("Velocity/$mph$")
for i in range(len(gear_timechanges)):
    plt.axvline(gear_timechanges[i], linestyle = "dashed", color = "k")
    
#%%
y = 0
pos = 0
elevation = []
hor = []
print(terrain)
for val in terrain:
    y += val
    pos += 10
    hor.append(pos)
    elevation.append(y*10)
plt.plot(hor, elevation)
plt.ylabel("Elevation \m")
plt.xlabel("Horizontal Position \m")
ax = plt.gca()
ax.set_aspect("auto")
#%%
throttle_num = 5
terrain, title = terraChoice("1") 
target_time = 75
distance = 1000
first_throttle = 50
ratio_guess = [0.01, 1, 0.01, 1]
bounds = [(0, 100)] 
result =  result = basinhopping(simulateInner, first_throttle, 
                       minimizer_kwargs={"method":"nelder-mead", "bounds": bounds, 
                                         "callback":throttlecallback}, 
                       niter_success=10, niter=25,interval=5,
                       stepsize= 20)



simulateInner(result.x[0])
print(energyConsump)
#%%
plt.figure(1)
plt.plot(arrTimes, arrVelocities, label = title )
plt.xlabel("Times/$s$")
plt.ylabel("Velocity/$mph$")

plt.figure(2)
plt.plot(arrTimes, arrTruePos, label = title )
plt.xlabel("Times/$s$")
plt.ylabel("Position/$m$")
l = 0
for posi in arrTruePos:
    if posi < 200:
        l += 1
plt.axhline(200)
plt.figure(1)
plt.axhline(arrVelocities[l])
plt.axvline(arrTimes[l])

#%% HERE
plt.figure(1)


throttle_num = 1
terrain, title = terraChoice("1") 
target_time = 75
distance = 1000
first_throttle = 100
bounds = [(0, 100)] 
simulateInner(first_throttle)
plt.plot(arrTimes, arrVelocities, label = title )
plt.xlabel("Times/$s$")
plt.ylabel("Velocity/$mph$")

print(energyConsump)

plt.figure(2)
plt.plot(arrTimes, arrTruePos, label = title )
plt.xlabel("Times/$s$")
plt.ylabel("Position/$m$")

#%%
m = 0
for v in arrVelocities:
    if v >= 60:
           
        break
    m += 1
plt.axvline(arrTimes[m], linestyle = "dashed", color = "black")
plt.axhline(60, linestyle = "dashed", color = "red")
print(arrTimes[m])
plt.legend(loc = "lower right")

plt.figure(2)
plt.plot(arrTruePos, arrVelocities, label = title)
plt.xlabel("Position/$m$")
plt.ylabel("Velocity/$mph$")
plt.legend(loc = "lower right")
