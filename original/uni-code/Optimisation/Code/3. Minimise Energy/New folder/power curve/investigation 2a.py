import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# Constants and Initial Values
mass = 1144  # mass of car (kg)
dragCoeff = 0.321  # drag coefficient
dens = 1.225  # air density (kg/m^3)
frontalArea = 1.9  # m^2
rollCoeff = 0.013  # rolling resistance coefficient
g = 9.81
rollResis = rollCoeff * g * mass

rimDiam = 0.4064  # 16 inch diameter rims (meters)
sidewallHeight = 0.1072  # meters
tireDiam = sidewallHeight * 2 + rimDiam
tireCirc = np.pi * tireDiam
p_initial = 0
timestep = 0.1

gearRatio = np.array([3.417, 1.958, 1.276, 0.943, 0.757, 0.634])
finalDrive = 3.941
engineRPM2 = np.arange(1000, 6600, 100)

# Power and Torque arrays with actual values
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
        terrain = [-0.03]*10**4 
        title = "Velocity-Time over downhill surface" 
    elif choice == "3": 
        terrain = [0.03]*10**4 ## constant uphill slope 
        title = "Velocity-Time over uphill surface" 
    elif choice == "4": ## changing slope 
        terrain = [0]*10**4 
        title = "Velocity-Time over mixed terrain" 
        for i in range(10**3): 
            if i >= 250 and i < 500: 
                terrain[i] = 0.083 
            elif i >= 500 and i < 750: 
                terrain[i] = -0.083 
    return terrain, title    
 
 
 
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
print(help(terraChoice)) 
terrain, title = terraChoice("1") 

# Efficiency curve
def efficCurve(RPM):
    a = -2.2 * 10**-8
    b = 2.3 * 10**-4
    c = 0.18
    effic = a * RPM**2 + b * RPM + c
    return max(effic, 0)


arrPositions = [] 
arrTimes = []
arrVelocities = []

# Simulation function to calculate energy consumption and time
def simulate(throttles):
    global velocity, distance, gear, time, arrVelocities, arrTimes
    velocity = 0
    distance = 0
    gear = 1
    time = 0
    energyConsump = 0  # Reset energy consumption

    while distance < journeyDistance:
        currentSegment = min(int(distance // segmentDistance), len(throttles) - 1)
        throttleValue = throttles[currentSegment]

        wheelRPM = velocity * 60 / tireCirc  # Calculate wheel RPM
 
        engineRPM = wheelRPM * gearRatio[gear-1] * finalDrive
        roundedengineRPM = round(wheelRPM * gearRatio[gear-1] * finalDrive, -2)
     
        interpolatedTorque = np.interp(engineRPM, engineRPM2, engineTorque)  # Interpolated torque

        efficiency = efficCurve(roundedengineRPM) * throttleValue  # Calculate efficiency

        # Calculate forces
        wheelForce = interpolatedTorque * efficiency * gearRatio[gear-1] * finalDrive / (tireDiam / 2)
        normalForce = contUpdate(p_initial)[2] 
        rollResis = rollCoeff * normalForce 
        mass_x = contUpdate(p_initial)[0] 
        dragForce = (0.5 * dens * dragCoeff * frontalArea * (velocity ** 2)) + rollResis + mass_x  
                
        # Update velocity and distance
        netForce = wheelForce - dragForce
        accel = netForce / mass
        deltaV = accel * timestep
        
        velocity += deltaV
        if velocity < 0:
            velocity = 0  # Prevent negative speed
        
        arrVelocities.append(velocity*2.24)
        arrTimes.append(time)
        
        deltaD = velocity * timestep + 0.5 * accel * timestep**2
        distance += deltaD
        
        deltaE = wheelForce * deltaD  # Energy consumption for this timestep
        energyConsump += deltaE  # Accumulate energy consumption
     
        if gear > 1:
            newGear = gear - 1
            if engineRPM < 700:
                gear -= 1
                        
        if gear < 6:
            newGear = gear + 1
            if newGearCheck(wheelRPM, newGear, efficiency, dragForce, deltaE):
                gear += 1
        
        time += timestep
        
    return energyConsump, time  # Return energy and time taken

def newGearCheck(wheelRPM, newGear, efficiency, dragForce, deltaE):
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
    newDeltaE = interpolatedPower * timestep
    
    return newDeltaE < deltaE


def timeObjective(ratios, throttle1Guess):
    def scaling(scalingConstant):
        scaledRatios = ratios * scalingConstant
        scaledThrottles = scaledRatios * throttle1Guess
        #print("1", ratios)
        #print("2", scaledRatios)
        #print("3", scaledThrottles)
        if np.any((scaledThrottles >= 1) | (scaledThrottles <= 0.1)):
            return 1e10, None
        _, totalTime = simulate(scaledThrottles)
        #print("4", totalTime - targetTime)
        #print()
        return abs(totalTime - targetTime)

    result = minimize(scaling, [1.0], method='Nelder-Mead',
                      options={'xatol': 1e-2, 'fatol': 1e-2})
    bestScaling = result.x
    adjustedRatios = ratios * bestScaling
    scaledThrottles = adjustedRatios * throttle1Guess
    if np.any((scaledThrottles >= 1) | (scaledThrottles <= 0.1)):
        return 1e10, None
    energy, totalTime = simulate(scaledThrottles)
    if abs(totalTime - targetTime) > 0.1:
        return 1e10, None
    return energy, scaledThrottles

def energyObjective(ratios):
    throttle1Guess = 0.5
    energy, _ = timeObjective(ratios, throttle1Guess)
    print(energy)
    return energy

throttle1Guess = 0.5
ratios = np.array([1.0, 1.0, 1.0])

# Journey Details
journeyDistance = 2000  # meters
targetTime = 200  # Target time for journey (seconds)
segments = 1 # Number of segments
segmentDistance = journeyDistance / segments
#%%
# Optimization with Nelder-Mead
result = minimize(
    energyObjective,                # Objective function
    ratios,                  # Starting point
    method='Nelder-Mead',           # Nelder-Mead optimization
    options={
        'xatol': 1e-2, 
        'fatol': 1000})   # Include tolerance for function value changes})               # Tolerance

#result = minimize(energyObjective, unscaledThrottles, method='Nelder-Mead', options={'xatol': 1e-3})
bestRatios = result.x
bestEnergy, bestScaledThrottles = timeObjective(bestRatios, throttle1Guess)
bestScaledThrottlesRounded = np.round(bestScaledThrottles * 1000) / 1000

print("Minimised energy value =", round(bestEnergy))
print("Scaled Throttles corresponding to the best energy =", bestScaledThrottlesRounded)

#%%

simulate([100])
plt.plot(arrTimes, arrVelocities)