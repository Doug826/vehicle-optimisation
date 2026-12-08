import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
 
 
# Initial Conditions
mass = 1144  # mass of car
dragCoeff = 0.321  # drag coefficient
dens = 1.225  # air density
frontalArea = 1.9  # m^2
rollCoeff = 0.013  # rolling resistance coefficient
g = 9.81
rollResis = rollCoeff * g * mass
 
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
 
# initial setup for plotting
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.25)
line, = ax.plot([], [], lw=2)
ax.set_xlim(0, 200)
ax.set_ylim(0, 150)
plt.xlabel("Time, t/s")
plt.ylabel("Velocity, v/mph")
 
# slider setup
ax_throttle = plt.axes([0.2, 0.1, 0.65, 0.03])
throttleSlider = Slider(ax_throttle, 'Throttle %', 0, 100, valinit=80)
 
# close button setup
closeAx = plt.axes([0.85, 0.05, 0.1, 0.05])
buttonHandle = Button(closeAx, 'Close')
 
stopSimulation = False
RPMCounter = 0
velocity = 0  # m/s
time = 0
gear = 1  # Start in 1st gear
 
arrTimes = []
arrVelocities = []
 
def closeCallback(event):
    global stopSimulation
    stopSimulation = True  # stop the simulation
    plt.close('all')  # close GUI
 
buttonHandle.on_clicked(closeCallback)
 
def simulate():
    global velocity, time, gear, stopSimulation
 
    while not stopSimulation:  # run until stopped
        throttleInput = throttleSlider.val  # get current throttle input
        efficiency = 0.65 * (throttleInput / 100)  # calculate efficiency based on throttle
 
        wheelRPM = velocity * 60 / tireCirc  # calculate wheel RPM
        engineRPM = round(wheelRPM * gearRatio[gear-1] * finalDrive, -2)
 
        RPMCounter = int(engineRPM / 100)  # for indexing
        RPMCounter = max(RPMCounter - 10, 0)  # ensure valid index
        
        # calculate driving force
        wheelForce = engineTorque[RPMCounter] * efficiency * gearRatio[gear-1] * finalDrive / (tireDiam / 2)
        dragForce = (0.5 * dens * dragCoeff * frontalArea * (velocity ** 2)) + rollResis
        
        netForce = wheelForce - dragForce
        accel = netForce / mass
        deltaV = accel * 0.1
        
        velocity += deltaV
        time += 0.1
        
        arrTimes.append(time)
        arrVelocities.append(velocity * 2.24)  # convert to mph
        
        # Real-time plot update
        line.set_data(arrTimes, arrVelocities)
        ax.set_xlim(0, max(arrTimes) + 1)
        ax.set_ylim(0, max(arrVelocities) + 10)
        plt.pause(0.01)
        
        if 59.8 < velocity * 2.24 < 60.2:
            print("0-60 time is:", time)
        
        if engineRPM >= 6400:
            if gear < 6:
                gear += 1
 
def update(val):
    # call simulate with changes in throttle
    simulate()
 
# initial simulation call
simulate()
 
throttleSlider.on_changed(update)
 
plt.show()
#%%
print(max(arrVelocities))