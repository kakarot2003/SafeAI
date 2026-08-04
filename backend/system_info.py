import platform
import psutil

print("=" * 45)
print("           SafeAI v0.1")
print("=" * 45)

# --------------------------
# System Information
# --------------------------

print("Operating System :", platform.system())
print("Release          :", platform.release())
print("Version          :", platform.version())
print("Machine          :", platform.machine())
print("Processor        :", platform.processor())

print()

# --------------------------
# CPU
# --------------------------

cpu = psutil.cpu_percent(interval=1)
print("CPU Usage        :", cpu, "%")

print()

# --------------------------
# RAM
# --------------------------

memory = psutil.virtual_memory()

print("Total RAM        :", round(memory.total / (1024**3),2), "GB")
print("Available RAM    :", round(memory.available / (1024**3),2), "GB")
print("RAM Usage        :", memory.percent,"%")

print()

# --------------------------
# Disk
# --------------------------

disk = psutil.disk_usage('/')

print("Disk Usage       :", disk.percent,"%")

print()

# --------------------------
# Battery
# --------------------------

battery = psutil.sensors_battery()

if battery:
    print("Battery          :", battery.percent,"%")
    print("Charging         :", battery.power_plugged)
else:
    print("Battery          : Not Available")
if battery.power_plugged:
    print("Charging         : Yes")
else:
    print("Charging         : No")