import math  
import numpy as np 
import matplotlib.pyplot as plt  
from matplotlib.widgets import Slider, Button 
from scipy.optimize import minimize, OptimizeResult, basinhopping
import time as tim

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
                         170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170,
                         170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 169.9, 169.6,
                         169.1, 168.3, 167.4, 166.2, 164.9, 163.3, 161.5, 159.5, 156.9,
                         154.1, 151.5, 148.9, 146.4, 143.4, 139.4, 134.4, 128.5, 121.6])

def efficCurve(RPM):
    a = -2.2*10**-8
    b = 2.3*10**-4
    c = 0.18
    effic = a*RPM**2 + b*RPM + c
    
    return max(effic, 0)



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
    if choice == "1": ## flat 
        terrain = [0]*10**4 
        title = "Velocity-Time over flat surface" 
    elif choice == "2":## constant downhill slope 
        terrain = [-0.083]*10**4 
        title = "Velocity-Time over downhill surface" 
    elif choice == "3": 
        terrain = [0.083]*10**4 ## constant uphill slope 
        title = "Velocity-Time over uphill surface" 
    elif choice == "4": ## changing slope 
        terrain = [0]*10**4 
        title = "Velocity-Time over mixed terrain" 
        for i in range(10**3): 
            if i >= 25 and i < 50: 
                terrain[i] = 0.083 
            elif i >= 50 and i < 75: 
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
    arrPositions.append(terra_pos*10) 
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



## CHOOSE YOUR TERRAIN HERE 
terrain, title = terraChoice("1") 
 
 

 
  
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


#def closeCallback(event): 
    #global stopSimulation 
    #stopSimulation = True  # stop the simulation 
    #plt.close('all')  # close GUI  
  
def simulateInner(throttle1): 
    
    global arrTimes, velocity, time, gear, stopSimulation, p_initial, taken_time
    global rollResis, energyConsump, arrVelocities
    global efficiency, engineRPM, energyConsump, throttleInput, arrTruePos
    global interpolatedTorque, deltaE

    arrTimes = [] 
    arrVelocities = []
    arrTruePos = [] 
    ## Wipes the arrays for each iteration
    ## The arrays are here as they can get quite large, 
    ## which may slow the code down
    
    stopSimulation = False 
    RPMCounter = 0 
    velocity = 0  # m/s 
    time = 0 
    timestep = 0.05
    gear = 1  # Start in 1st gear 
    taken_time = None 
    energyConsump = 0
    throttle1 = throttle1[0]
   
    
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
    
            
        if relative_pos >= len(throttle_ratios):
            relative_pos = throttle_num - 1

        ## assigns the throttle input to throttle dependent on the position
        if relative_pos == 0:
           
            throttleInput = float(throttle1)
           
        else:
            throttleInput = float(throttle_ratios[relative_pos-1]* throttle1)
            
        wheelRPM = (velocity * 60) / tireCirc  # m/s 
       
        engineRPM = wheelRPM * gearRatio[gear-1] * finalDrive
        roundedengineRPM = round(engineRPM, -2)
        #arrEngineRPM.append(engineRPM) 
     
         
        RPMCounter = int(engineRPM / 100)  # for indexing 
        RPMCounter = max(RPMCounter - 10, 0)  # ensure valid index 
        #arrRPMCounter.append(RPMCounter) 
        
       
        throttleValue = (throttleInput / 100) 
     
        efficiency = efficCurve(roundedengineRPM) * throttleValue  # calculate efficiency based on throttle 
       
        interpolatedTorque = np.interp(engineRPM, engineRPM2, engineTorque) 
        
        efficiency = efficCurve(engineRPM) * throttleValue# Interpolated torque
        
        
        ## driving force 
        wheelForce = interpolatedTorque * efficiency * gearRatio[gear-1] * finalDrive / (tireDiam / 2)
       
        normalForce = contUpdate(p_initial)[2] 
        rollResis = rollCoeff * normalForce 
        mass_x = contUpdate(p_initial)[0] 
        
        dragForce = (0.5 *  1.225* dragCoeff * frontalArea * (velocity**2)) + rollResis + mass_x 
        
        netForce = wheelForce - dragForce  ## force diagram 
      
        accel = netForce/mass 
         
        deltaV = accel * timestep 
        
      
        
        velocity += deltaV 
    
    
        if velocity < 0:
            stopSimulation = True
            
            return 10**9
        arrVelocities.append(velocity*2.24)  
        arrTimes.append(time)# convert to mph 
        deltaD = (velocity*timestep) 
        p_initial += deltaD
        deltaE = deltaD * wheelForce  # to trace energy consumption for fuel usage
        energyConsump += deltaE
        
        arrTruePos.append(p_initial)
        time += timestep 
        
        
        if gear > 1:
            newGear = gear - 1
            if engineRPM < 700:
       
                gear -= 1
        
        if gear < 6:
            
            newGear = gear + 1
            if newGearCheck(wheelRPM, newGear, efficiency, dragForce, deltaE):
                
                gear += 1
                
                
        if velocity*2.24 > 60:
            switchtime.append(time)
        
        
        
        ## It the distance has been reached then stop the loop
        
        if p_initial >= distance:
            taken_time = abs(time - target_time)
            
            
            stopSimulation = True 
     
            return taken_time ## REQUIRED FOR THE MINIMISE FUNCTION TO WORK
 
def newGearCheck(wheelRPM, newGear, efficiency, dragForce, deltaE):
    global newInterpolatedTorque, newInterpolatedTorque
    newEngineRPM = wheelRPM * gearRatio[newGear - 1] * finalDrive

       
    newInterpolatedPower = np.interp(newEngineRPM, engineRPM2, power)

    newInterpolatedTorque = np.interp(newEngineRPM, engineRPM2, engineTorque)
   
    
    if newGearValidate(newInterpolatedTorque, efficiency, newGear, dragForce):
        
        if newGearEffic(deltaE, newInterpolatedPower):
            return True
        else:
            return False
    else:
        return False
    
def newGearValidate(newInterpolatedTorque, efficiency, newGear, dragForce):
        
    newWheelForce = newInterpolatedTorque * efficiency * gearRatio[newGear-1] * finalDrive / (tireDiam / 2)
    newNetForce = newWheelForce - dragForce
        
    newAccel = newNetForce / mass
    newDeltaV = newAccel * timestep
    if newDeltaV > 0:
        return True
    else:
        return False

def newGearEffic(deltaE, interpolatedPower):
    newDeltaE = interpolatedPower * timestep * 10**3
    return newDeltaE < deltaE
    
    
def simulateOuter(ratios):
    global distance, target_time, throttle_ratios, throttle_results, cycle, energyConsump
    global min_throttle_1
    # Target Distance with Times (Arbitrary) 


    ## Guess for the intial throttle
    first_throttle = [100]
     

    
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
                          niter_success=5, niter=10,interval=3, T = 1,
                          stepsize= 5)
    
    plt.plot(arrTimes, arrTruePos)

    ## uses the optimal throttle
    min_throttle_1 = result.x[0]
    
    throttle_results = []
    throttle_results.append(min_throttle_1)
   
    for ratio in ratios:
        throttle_results.append(ratio*min_throttle_1)
  
    val  = 1
    for throttle in throttle_results:
        if throttle > 100 or throttle < 1:
            energyConsump = 10**20
            print(energyConsump)
            return energyConsump
            break
        elif val == throttle_num:
            throttle_ratios = ratios
            simulateInner(min_throttle_1)
            print(energyConsump)
            return energyConsump
 
        val += 1
    




distance = 5000
target_time = 200

throttle_num = 1
 
throttle_ratios = [5] * (throttle_num - 1)
first_throttle = [100]

simulateInner(first_throttle)
plt.figure(1)

plt.plot(arrTimes, arrVelocities)
plt.xlabel("Times/$s$")
plt.ylabel("Velocity/$mph$")

plt.axvline(switchtime[0], color = "black", linestyle = "dashed")
plt.axhline(60, linestyle = "dashed", color = "red")