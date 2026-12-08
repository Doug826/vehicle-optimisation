import numpy as np
from scipy.optimize import minimize

def fun(x):
    return np.sin(x)
x0= np.pi

sol = minimize(fun, x0, method = "powell")  
print(sol.x)  
#%%
