import psutil

print("=" * 90)
print("SafeAI Process Scanner")
print("=" * 90)

print(f"{'PID':<8}{'Process':<30}{'CPU %':<10}{'RAM (MB)':<12}")

print("-" * 90)

for process in psutil.process_iter(['pid', 'name', 'memory_info']):
    try:
        pid = process.info['pid']
        name = process.info['name']

        cpu = process.cpu_percent(interval=0.1)

        ram = process.info['memory_info'].rss / (1024 * 1024)

        print(f"{pid:<8}{name:<30}{cpu:<10}{ram:.2f}")

    except (psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess):
        continue 