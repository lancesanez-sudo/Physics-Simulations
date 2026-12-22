
"""
Simulation: Car Crash
Simulates the motion of a car with a high velocity in a car crash, undergoing crumple zone deformation and decceleration.
"""

import numpy as np
import matplotlib.pyplot as plt

# --- Vehicle & Crash Inputs ---
m = 1750          # kg
v0 = 16           # m/s (~35 mph NHTSA baseline)
a_target = 250    # m/s^2 (~25.5g)
crush_distance = (v0 ** 2) / (2 * a_target)
n = 0.6           # structural efficiency factor
L_rail = crush_distance / n

# --- Rail Geometry & Material ---
sigma = 2 * (10**9) # Dynamic flow stress of UHSS in Pa
b = 0.075           # width of tube cross-section (m)
wt = 0.002          # tube thickness (m)
P_m = 13.06 * sigma * (b**(1/3)) * (wt**(5/3)) # Mean crush force per rail (N)
P_m_total = 2 * P_m # Total crush force for two parallel rails (N)

# --- Safety Thresholds ---
max_stroke = L_rail * n  # Usable crush space (m)
max_safe_g = 35.0        # Max survivable peak deceleration (Gs)
g_standard = 9.81        # m/s^2

# --- Simulation Setup ---
x = 0.0
v = v0                   # FIX 1: Track current velocity separately from v0
peak_g = 0.0
bottomed_out = False

time_history = []
velocity = []
displacement = []
g_force_history = []

dt = 0.0001
t = np.arange(0, 10, dt)

# --- Time-Stepping Loop ---
for current_time in t:
    F_crush = P_m_total
    a = -F_crush / m

    # Track G-force
    current_g = abs(a) / g_standard
    if current_g > peak_g:
        peak_g = current_g

    # Update kinematics
    v = v + a * dt
    x = x + v * dt

    # Store data for plotting (only during the actual crash)
    time_history.append(current_time)
    velocity.append(max(0, v))
    displacement.append(x)
    g_force_history.append(current_g)

    # CONDITIONAL 1: Did the crumple zone bottom out?
    if x >= max_stroke and v > 0:
        bottomed_out = True
        break

    # CONDITIONAL 2: Did the car come to a complete stop?
    if v <= 0:
        break

# --- Post-Crash Safety Verdict ---
print(f"Crash Duration: {time_history[-1]*1000:.1f} ms")
print(f"Total Crush:    {x:.3f} m (Max Allowed: {max_stroke:.3f} m)")
print(f"Peak Decel:     {peak_g:.1f} g (Max Allowed: {max_safe_g:.1f} g)\n")

if bottomed_out:
    print(f"VERDICT: UNSAFE (Bottomed Out) - Cabin intrusion occurred with {v:.1f} m/s remaining.")
elif peak_g > max_safe_g:
    print(f"VERDICT: UNSAFE (Too Stiff) - Stopped in time, but G-forces exceeded {max_safe_g}g.")
else:
    print("VERDICT: SAFE - Car stopped within the crumple zone and within safe G-force limits.")

plt.plot(time_history, velocity)
plt.xlabel("Time (s)")
plt.ylabel("Velocity (m/s)")
plt.title("Vehicle Velocity Over Time")
plt.grid()
plt.show()

plt.plot(time_history, displacement)
plt.xlabel("Time (s)")
plt.ylabel("Displacement (m)")
plt.title("Crumple Zone Displacement Over Time")
plt.grid()
plt.show()
