import math  
import numpy as np 
import matplotlib.pyplot as plt  
from matplotlib.widgets import Slider, Button 
from scipy.optimize import minimize, OptimizeResult

  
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
                         170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 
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
distance = 1000 
taken_time = None 
energyConsump = 0

def callback(intermediate_result: OptimizeResult):
    
    current_x = intermediate_result.x  # current parameter values (e.g., throttle input)
    current_fun = intermediate_result.fun  # current objective function value (e.g., taken_time)
    
    # Print or log the intermediate results (or perform any other action)
    print("Current throttle: {0} | Current time: {1}".format(current_x, current_fun))
 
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
#print(help(terraChoice)) 
terrain, title = terraChoice("1") 
 
 
  
# initial setup for plotting 
#fig, ax = plt.subplots() 
#plt.subplots_adjust(bottom=0.25) 
#line, = ax.plot([], [], lw=2) 
#ax.set_xlim(0, 200) 
#ax.set_ylim(0, 150) 
#plt.xlabel("Time, t/s") 
#plt.ylabel("Velocity, v/mph") 
  
# slider setup 
#ax_throttle = plt.axes([0.2, 0.1, 0.65, 0.03]) 
 
 
#throttleSlider = Slider(ax_throttle, 'Throttle %', 0, 100, valinit=100) 
  
# close button setup 
#closeAx = plt.axes([0.85, 0.05, 0.1, 0.05]) 
#buttonHandle = Button(closeAx, 'Close') 
  
 
  
arrPositions = [] 
arrTimes = []  
arrVelocities = [] 
arrEngineRPM = [] 
arrWheelForce = [] 
arrDragForce = [] 
arrAccel = [] 
arrRPMCounter = [] 
takenTimes = []
throttleInputs = []
throttles1 = []
throttles2 = []

#def closeCallback(event): 
    #global stopSimulation 
    #stopSimulation = True  # stop the simulation 
    #plt.close('all')  # close GUI  
  
def simulate(t): 
    
    global arrTimes, velocity, time, gear, stopSimulation, p_initial, taken_time, rollResis, energyConsump, arrVelocities,efficiency, engineRPM
    arrTimes = [] 
    arrVelocities = []
    arrPositions = [] 
    stopSimulation = False
    RPMCounter = 0
    velocity = 0  # m/s
    time = 0
    gear = 1  # Start in 1st gear
    taken_time = None
    p_initial = 0 
    
    ## to check which throttle we use
     
    ## This picks the throttle input based on how far of the journey the car
    ## has completed
    check = distance // throttle_num ## 5 throttle inputs
    relative_pos = p_initial // check
    
    throttleInput = t[relative_pos]
   
    
    while not stopSimulation:  # run until stopped 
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
        
        dragForce = (0.5 *  dragCoeff * frontalArea * (velocity**2)) + rollResis + mass_x 
        
        netForce = wheelForce - dragForce  ## force diagram 
      
        accel = netForce/mass 
         
        deltaV = accel * timestep 
        
        deltaE = power[RPMCounter] *timestep  # to trace energy consumption for fuel usage
        energyConsump += deltaE
         
        velocity += deltaV 
        if velocity < 0:
            stopSimulation = True
            print("hey")
            return float("inf")
        arrVelocities.append(velocity*2.24)  
        arrTimes.append(time)# convert to mph 
        #if velocity * 2.24 > 59.8 and velocity * 2.24 < 60.2: 
           # print("0-60 time is: ", (time)) 
         
        #line.set_data(arrTimes, arrVelocities) 
        #ax.set_xlim(0, max(arrTimes) + 1) 
        #ax.set_ylim(0, max(arrVelocities) + 10) 
 
         
         
        p_initial += (velocity*timestep) 
         
        time += timestep 
         
         
        ## if the difference   
        ## between the velocities is too small stop the loop   
        #if accel < 0.001:   
            #stopSimulation = True  
            #vMax = velocity*2.24 
            #print(vMax) 
        if engineRPM >= 6400: 
            if gear < 6: 
                gear +=1 
                #print(gear) 
                
                
        if p_initial >= distance and taken_time == None:
            taken_time = abs(time - target_time)
            
            
            stopSimulation = True 
            return taken_time
   
      
        
## Target Distance with Times    
distance = 10000
target_time = 373


##Initial guesses for the throttle

throttle_num = 2
t0 = [64,20]
## Limits for the throttles - can only go from 0 to 100%
b = (0, 100)
bounds = [b] * throttle_num
throttlePositions = np.linspace(0, distance, throttle_num)

## Minimisation method
## takes the function simulation and uses the throttle input


result = minimize(simulate, t0, method = "nelder-mead", bounds = bounds,
                  options={'disp': True}, 
                  callback = callback)
              

## Plot to show the throttle inputs over the given distance
plt.figure(1)
plt.xlim(0, distance)
plt.ylim(0, 100)

throttles = result.x
plt.bar(throttlePositions, throttles, align="edge", width = distance//2)
plt.title("Throttle inputs over the given distance")
plt.ylabel("Throttle Input/%")
plt.xlabel("Positions")

#%%
## Plot showing how the minimisation function zeroes in on the optimal method
## of throttle input (Currently only works for two throttles)
plt.figure(2)   
plt.plot(throttles1, throttles2)
plt.title("Throttle inputs for a given speed")
plt.xlabel("1st Throttle Input/%")
plt.ylabel("2nd Throttle Input/%")
plt.axvline(result.x[0], linestyle = "--")
plt.axhline(result.x[1], color = "red", linestyle = "--")

#%%

## Velocity time graph with the optimal throttle input
plt.figure(3)

simulate(result.x)
plt.plot(arrTimes, arrVelocities)
plt.title("Velocity Time Graph with Optimal Throttle")
plt.xlabel("Time/s")
plt.ylabel("Velocity/mph")


#def update(val): 
    # call simulate with changes in throttle 
    #simulate() 
  
# initial simulation call 
#simulate() 
  
#throttleSlider.on_changed(update) 
  
plt.show() 
 
  