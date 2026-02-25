from generated.protobuf import dense_sample_data_pb2 as dense
from generated.protobuf import sparse_sample_data_pb2 as sparse
from generated.protobuf import mixed_sample_data_pb2 as mixed

def dense_serializer(data):
    """
    Converts a list of dense data dictionaries into a Protobuf binary payload.
    Iterates through the raw data and populates the generated Protobuf classes.
    """
    dense_data = dense.DenseDataList()
    for item in data:
        entry = dense_data.entries.add()
        entry.ts = item['ts']
        entry.machine_id = item['machine_id']
        entry.temp_c = item['temp_c']
        entry.pressure_psi = item['pressure_psi']
        entry.rpm = item['rpm']
        entry.vibration_hz = item['vibration_hz']
    return dense_data.SerializeToString()

def dense_deserializer(payload):
    """Parses a Protobuf binary payload back into a DenseDataList object."""
    dense_data = dense.DenseDataList()
    dense_data.ParseFromString(payload)
    return dense_data

def sparse_serializer(data):
    """
    Converts sparse data into a Protobuf binary payload.
    Dynamically skips null values to ensure maximum payload compression.
    """
    if isinstance(data, dict):
        data = [data]
    sparse_data = sparse.SparseDataList()
    for item in data:
        entry = sparse_data.entries.add()
        entry.building_id = item['building_id']
        entry.timestamp = item['timestamp']
        for zone_values in item['zones']:
            zone = entry.zones.add()
            zone.zone_id = zone_values['zone_id']
            if zone_values.get('temp') is not None:
                zone.temp = zone_values['temp']
            if zone_values.get('humidity') is not None:
                zone.humidity = zone_values['humidity']
            if zone_values.get('occupancy') is not None:
                zone.occupancy = zone_values['occupancy']
            if zone_values.get('smoke_detector') is not None:
                zone.smoke_detector = zone_values['smoke_detector']
            if zone_values.get('co2_ppm') is not None:
                zone.co2_ppm = zone_values['co2_ppm']
            if zone_values.get('window_open') is not None:
                zone.window_open = zone_values['window_open']
            if zone_values.get('light_level') is not None:
                zone.light_level = zone_values['light_level']
            if zone_values.get('water_leak') is not None:
                zone.water_leak = zone_values['water_leak']
    return sparse_data.SerializeToString()

def sparse_deserializer(payload):
    """Parses a Protobuf binary payload back into a SparseDataList object."""
    sparse_data = sparse.SparseDataList()
    sparse_data.ParseFromString(payload)
    return sparse_data

def mixed_serializer(data):
    """
    Converts mixed, hierarchical data into a Protobuf binary payload.
    Maps nested objects and repeated arrays to their respective Protobuf messages.
    """
    if isinstance(data, dict):
        data = [data]
    mixed_data = mixed.MixedDataList()
    for item in data:
        entry = mixed_data.entries.add()
        entry.asset_id = item['asset_id']
        entry.type = item['type']
        entry.firmware_version = item['firmware_version']
        entry.is_active = item['is_active']
        
        entry.battery.level_pct = item['battery']['level_pct']
        entry.battery.cycles = item['battery']['cycles']
        entry.battery.is_charging = item['battery']['is_charging']
        
        entry.location.lat = item['location']['lat']
        entry.location.lon = item['location']['lon']
        entry.location.accuracy_m = item['location']['accuracy_m']
        
        for err in item['recent_errors']:
            error_entry = entry.recent_errors.add()
            error_entry.code = err['code']
            error_entry.msg = err['msg']
            error_entry.ts = err['ts']
            
        entry.network_stats.signal_strength_dbm = item['network_stats']['signal_strength_dbm']
        entry.network_stats.packet_loss_pct = item['network_stats']['packet_loss_pct']
        entry.network_stats.bytes_tx = item['network_stats']['bytes_tx']
        entry.network_stats.bytes_rx = item['network_stats']['bytes_rx']
        
    return mixed_data.SerializeToString()

def mixed_deserializer(payload):
    """Parses a Protobuf binary payload back into a MixedDataList object."""
    mixed_data = mixed.MixedDataList()
    mixed_data.ParseFromString(payload)
    return mixed_data

# Maps each dataset profile to its specific (serializer, deserializer) tuple
FUNCTIONS = {
    "dense": (dense_serializer, dense_deserializer),
    "sparse": (sparse_serializer, sparse_deserializer),
    "mixed": (mixed_serializer, mixed_deserializer)
}