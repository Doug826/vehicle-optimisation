import math 
import numpy as np
import matplotlib.pyplot as plt 
 
 
## Initial Conditions 
mass = 1144  ## mass of car 
dragCoeff = 0.321  ##drag coefficient 
dens = 1.225  # air density
frontalArea = 1.9  ## m^2
rollCoeff = 0.013  ## rolling resistance coefficient
g = 9.81
rollResis = rollCoeff * g * mass
 
rimDiam = 0.4064  ##16 inch diameter rims
sidewallHeight = 0.1072  ## meters
tireDiam = sidewallHeight*2 + rimDiam
tireCirc = np.pi * tireDiam
 
gearRatio = np.array([3.417,1.958,1.276,0.943,0.757,0.634])
gear = np.array([1,2,3,4,5,6])
finalDrive = 3.941 
 
 
engineRPM2 = np.arange(1000, 6600, 100)
 
power = np.array([12.5,15.6,18.7,21.8,24.9,26.7,28.5,30.3,32,33.8,35.6,37.4
                 ,39.2,40.9,42.7,44.5,46.3,48.1,49.8,51.6,53.4,55.2,57
                 ,58.7,60.5,62.3,64.1,65.9,67.7,69.4,71.2,73,74.8,76.6
                 ,78.3,80.1,81.8,83.5,85,86.4,87.7,88.8,89.8,90.6,91.3
                 ,91.9,92,92,92,92,92,91.6,90.5,88.7,86.1,82.8])
 
engineTorque = np.array([119,135.2,148.8,160.2,170,170,170,170,170,170,170,170,170
                   ,170,170,170,170,170,170,170,170,170,170,170,170,170,170
                   ,170,170,170,170,170,170,170,170,170,170,170,169.9,169.6
                   ,169.1,168.3,167.4,166.2,164.9,163.3,161.5,159.5,156.9
                   ,154.1,151.5,148.9,146.4,143.4,139.4,134.4,128.5,121.6])
 
plt.figure(0)
plt.plot(engineRPM2,power)
 
plt.xlabel("Engine RPM") 
plt.ylabel("Power (KW)")
 
 
 
RPMCounter = 0
velocity = 0  # m/s
time = 0 
gear = 1
plateau = False 
efficiency = 0.65
 
 
 
arrTimes = [] 
arrVelocities = []
arrEngineRPM = []
arrWheelForce = []
arrDragForce = []
arrAccel = []
arrRPMCounter = []
 
 
 
while plateau == False and gear < 7:
    wheelRPM = velocity * 60 / tireCirc  # m/s
 
    engineRPM = round(wheelRPM * gearRatio[gear-1] * finalDrive, -2)
    arrEngineRPM.append(engineRPM)
    
    RPMCounter = int(engineRPM / 100)  # for indexing
    if RPMCounter > 10:
        RPMCounter -= 10  # only have torque numbers for >= 1000 rpm
    else:
        RPMCounter = 0
    arrRPMCounter.append(RPMCounter)
    
    ## driving force
    wheelForce = engineTorque[RPMCounter] * efficiency * gearRatio[gear-1] * finalDrive / (tireDiam/2)
    arrWheelForce.append(wheelForce)
    
    dragForce = (0.5 * dens * dragCoeff * frontalArea * (velocity**2)) + rollResis
    arrDragForce.append(dragForce)
    
    netForce = wheelForce - dragForce  ## force diagram
 
    accel = netForce/mass
    arrAccel.append(accel)
    
    deltaV = accel * 0.1
    
    velocity += deltaV
    arrVelocities.append(velocity*2.24)  # convert to mph
    if velocity * 2.24 > 59.8 and velocity * 2.24 < 60.2:
        print("0-60 time is: ", (time))
    
    time += 0.1    
    arrTimes.append(time)
    
    ## if the difference  
    ## between the velocities is too small stop the loop  
    if accel < 0.001:  
        plateau = True 
        vMax = velocity*2.24
        print(vMax)
    
    if engineRPM >= 6400:
        if gear < 6:
            gear +=1
            RPMCounterNew = round(wheelRPM * gearRatio[gear-1] * finalDrive/100)
            RPMCounter = RPMCounterNew
        else:
            plateau = True  # if it runs out of gears stop the loop
            vMax = velocity*2.24
            print(vMax)
 
 
 
plt.figure(1)
plt.axhline(y = vMax, color = "red", linestyle = "-")  
plt.plot(arrTimes,arrVelocities) 
 
plt.xlabel("Time, t/s") 
plt.ylabel("Velocity, v/mph") 
 
 
 
#%%     
