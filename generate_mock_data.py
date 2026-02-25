import json
import random
import datetime
import os

NUM_ENTRIES = 10000
OUTPUT_DIR = "data"

def generate_dense(num_entries=NUM_ENTRIES):
    """Generates a massive dataset with a flat, dense structure."""
    data = []
    base_ts = 1708516000
    for i in range(num_entries):
        data.append({
            "ts": base_ts + i,
            "machine_id": f"M-{(i % 50) + 1:03d}",
            "temp_c": round(random.uniform(80.0, 95.0), 1),
            "pressure_psi": round(random.uniform(115.0, 125.0), 1),
            "rpm": random.randint(3400, 3500),
            "vibration_hz": round(random.uniform(40.0, 50.0), 1)
        })
    return data

def generate_sparse(num_entries=NUM_ENTRIES):
    """Generates a massive dataset with a sparse, nested structure and missing values."""
    data = []
    base_time = datetime.datetime(2026, 2, 25, 12, 0, 0)
    for i in range(num_entries):
        zones = []
        for z in range(random.randint(1, 4)):
            zone = {"zone_id": f"Z-{z+1}"}
            
            if random.random() > 0.5: zone["temp"] = round(random.uniform(20.0, 26.0), 1)
            if random.random() > 0.5: zone["humidity"] = random.randint(30, 60)
            if random.random() > 0.5: zone["occupancy"] = random.choice([True, False])
            if random.random() > 0.5: zone["smoke_detector"] = False
            if random.random() > 0.5: zone["co2_ppm"] = random.randint(400, 800)
            if random.random() > 0.5: zone["window_open"] = random.choice([True, False])
            if random.random() > 0.5: zone["light_level"] = random.randint(0, 100)
            if random.random() > 0.8: zone["water_leak"] = False
            
            zones.append(zone)
            
        data.append({
            "building_id": f"BLDG-{(i % 10) + 1}",
            "timestamp": (base_time + datetime.timedelta(minutes=i)).isoformat() + "Z",
            "zones": zones
        })
    return data

def generate_mixed(num_entries=NUM_ENTRIES):
    """Generates a massive dataset with a mixed, highly hierarchical structure."""
    data = []
    base_ts = 1708516000
    for i in range(num_entries):
        errors = []
        for _ in range(random.randint(0, 2)):
            errors.append({
                "code": f"E{random.randint(10, 99)}",
                "msg": random.choice(["Sensor timeout", "Calibration needed", "Network drop"]),
                "ts": base_ts + i - random.randint(1, 1000)
            })
            
        data.append({
            "asset_id": f"AGV-{i+1:04d}",
            "type": "AGV",
            "firmware_version": f"v{random.randint(1,3)}.{random.randint(0,9)}.{random.randint(0,15)}",
            "is_active": random.choice([True, True, False]),
            "battery": {
                "level_pct": round(random.uniform(5.0, 100.0), 1),
                "cycles": random.randint(10, 500),
                "is_charging": random.choice([True, False])
            },
            "location": {
                "lat": round(random.uniform(-90.0, 90.0), 6),
                "lon": round(random.uniform(-180.0, 180.0), 6),
                "accuracy_m": round(random.uniform(0.5, 5.0), 1)
            },
            "recent_errors": errors,
            "network_stats": {
                "signal_strength_dbm": random.randint(-90, -40),
                "packet_loss_pct": round(random.uniform(0.0, 2.5), 2),
                "bytes_tx": random.randint(1000, 500000),
                "bytes_rx": random.randint(1000, 500000)
            }
        })
    return data

def main():
    print(f"Generating mock datasets ({NUM_ENTRIES} entries each)...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    datasets = {
        "dense_sample_data.json": generate_dense,
        "sparse_sample_data.json": generate_sparse,
        "mixed_sample_data.json": generate_mixed
    }
    
    for filename, generator_func in datasets.items():
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "w") as f:
            json.dump(generator_func(), f, indent=2)
        print(f"Saved: {filepath}")
        
    print("\nGeneration complete. Run main.py to execute the benchmark.")

if __name__ == "__main__":
    main()