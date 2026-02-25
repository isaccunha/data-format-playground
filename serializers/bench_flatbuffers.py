import flatbuffers

from generated.flatbuffers.DenseData import DenseDataList, DenseDataEntry
from generated.flatbuffers.SparseData import SparseDataList, SparseDataEntry, ZoneInfo
from generated.flatbuffers.MixedData import (
    MixedDataList, MixedDataEntry, BatteryInfo, 
    LocationInfo, RecentErrorsInfo, NetworkStatsInfo
)

def dense_serializer(data):
    """
    Converts a list of dense data dictionaries into a FlatBuffers binary payload.
    Constructs the buffer bottom-up, allocating strings first, then tables, 
    and finally prepending offsets to vectors in reverse order.
    """
    builder = flatbuffers.Builder(1024)
    entry_offsets = []
    for item in data:
        machine_id_offset = builder.CreateString(item['machine_id'])
        DenseDataEntry.Start(builder)
        DenseDataEntry.AddTs(builder, int(item['ts']))
        DenseDataEntry.AddMachineId(builder, machine_id_offset)
        DenseDataEntry.AddTempC(builder, float(item['temp_c']))
        DenseDataEntry.AddPressurePsi(builder, float(item['pressure_psi']))
        DenseDataEntry.AddRpm(builder, int(item['rpm']))
        DenseDataEntry.AddVibrationHz(builder, float(item['vibration_hz']))
        entry_offsets.append(DenseDataEntry.End(builder))
    DenseDataList.StartEntriesVector(builder, len(entry_offsets))
    for offset in reversed(entry_offsets):
        builder.PrependUOffsetTRelative(offset)
    entries_vector = builder.EndVector()
    DenseDataList.Start(builder)
    DenseDataList.AddEntries(builder, entries_vector)
    root = DenseDataList.End(builder)
    builder.Finish(root)
    return builder.Output()

def dense_deserializer(payload):
    """Provides zero-copy access to a FlatBuffers binary payload as a DenseDataList object."""
    return DenseDataList.DenseDataList.GetRootAsDenseDataList(payload, 0)

def sparse_serializer(data):
    """
    Converts sparse data into a FlatBuffers binary payload.
    Dynamically skips null values to ensure maximum payload compression 
    and builds nested table structures bottom-up.
    """
    if isinstance(data, dict):
        data = [data]
    builder = flatbuffers.Builder(1024)
    building_offsets = []
    for item in data:
        building_id_offset = builder.CreateString(item['building_id'])
        timestamp_offset = builder.CreateString(item['timestamp'])
        zone_offsets = []
        for zone_values in item['zones']:
            zone_id_offset = builder.CreateString(zone_values['zone_id'])
            ZoneInfo.Start(builder)
            ZoneInfo.AddZoneId(builder, zone_id_offset)
            if zone_values.get('temp') is not None: ZoneInfo.AddTemp(builder, float(zone_values['temp']))
            if zone_values.get('humidity') is not None: ZoneInfo.AddHumidity(builder, int(zone_values['humidity']))
            if zone_values.get('occupancy') is not None: ZoneInfo.AddOccupancy(builder, bool(zone_values['occupancy']))
            if zone_values.get('smoke_detector') is not None: ZoneInfo.AddSmokeDetector(builder, bool(zone_values['smoke_detector']))
            if zone_values.get('co2_ppm') is not None: ZoneInfo.AddCo2Ppm(builder, int(zone_values['co2_ppm']))
            if zone_values.get('window_open') is not None: ZoneInfo.AddWindowOpen(builder, bool(zone_values['window_open']))
            if zone_values.get('light_level') is not None: ZoneInfo.AddLightLevel(builder, int(zone_values['light_level']))
            if zone_values.get('water_leak') is not None: ZoneInfo.AddWaterLeak(builder, bool(zone_values['water_leak']))
            zone_offsets.append(ZoneInfo.End(builder))
        SparseDataEntry.StartZonesVector(builder, len(zone_offsets))
        for offset in reversed(zone_offsets):
            builder.PrependUOffsetTRelative(offset)
        zones_vector = builder.EndVector()
        SparseDataEntry.Start(builder)
        SparseDataEntry.AddBuildingId(builder, building_id_offset)
        SparseDataEntry.AddTimestamp(builder, timestamp_offset)
        SparseDataEntry.AddZones(builder, zones_vector)
        building_offsets.append(SparseDataEntry.End(builder))
    SparseDataList.StartEntriesVector(builder, len(building_offsets))
    for offset in reversed(building_offsets):
        builder.PrependUOffsetTRelative(offset)
    entries_vector = builder.EndVector()
    SparseDataList.Start(builder)
    SparseDataList.AddEntries(builder, entries_vector)
    root = SparseDataList.End(builder)
    builder.Finish(root)
    return builder.Output()

def sparse_deserializer(payload):
    """Provides zero-copy access to a FlatBuffers binary payload as a SparseDataList object."""
    return SparseDataList.SparseDataList.GetRootAsSparseDataList(payload, 0)

def mixed_serializer(data):
    """
    Converts mixed, hierarchical data into a FlatBuffers binary payload.
    Manages the bottom-up allocation of nested objects, strings, and repeated arrays 
    before building the parent structures.
    """
    if isinstance(data, dict):
        data = [data]
    builder = flatbuffers.Builder(1024)
    mixed_offsets = []
    for item in data:
        asset_id_offset = builder.CreateString(item['asset_id'])
        type_offset = builder.CreateString(item['type'])
        firmware_offset = builder.CreateString(item['firmware_version'])
        BatteryInfo.Start(builder)
        BatteryInfo.AddLevelPct(builder, float(item['battery']['level_pct']))
        BatteryInfo.AddCycles(builder, int(item['battery']['cycles']))
        BatteryInfo.AddIsCharging(builder, bool(item['battery']['is_charging']))
        battery_offset = BatteryInfo.End(builder)
        LocationInfo.Start(builder)
        LocationInfo.AddLat(builder, float(item['location']['lat']))
        LocationInfo.AddLon(builder, float(item['location']['lon']))
        LocationInfo.AddAccuracyM(builder, float(item['location']['accuracy_m']))
        location_offset = LocationInfo.End(builder)
        NetworkStatsInfo.Start(builder)
        NetworkStatsInfo.AddSignalStrengthDbm(builder, int(item['network_stats']['signal_strength_dbm']))
        NetworkStatsInfo.AddPacketLossPct(builder, float(item['network_stats']['packet_loss_pct']))
        NetworkStatsInfo.AddBytesTx(builder, int(item['network_stats']['bytes_tx']))
        NetworkStatsInfo.AddBytesRx(builder, int(item['network_stats']['bytes_rx']))
        network_offset = NetworkStatsInfo.End(builder)
        error_offsets = []
        for err in item['recent_errors']:
            code_offset = builder.CreateString(err['code'])
            msg_offset = builder.CreateString(err['msg'])
            RecentErrorsInfo.Start(builder)
            RecentErrorsInfo.AddCode(builder, code_offset)
            RecentErrorsInfo.AddMsg(builder, msg_offset)
            RecentErrorsInfo.AddTs(builder, int(err['ts']))
            error_offsets.append(RecentErrorsInfo.End(builder))
        MixedDataEntry.StartRecentErrorsVector(builder, len(error_offsets))
        for offset in reversed(error_offsets):
            builder.PrependUOffsetTRelative(offset)
        errors_vector = builder.EndVector()
        MixedDataEntry.Start(builder)
        MixedDataEntry.AddAssetId(builder, asset_id_offset)
        MixedDataEntry.AddType(builder, type_offset)
        MixedDataEntry.AddFirmwareVersion(builder, firmware_offset)
        MixedDataEntry.AddIsActive(builder, bool(item['is_active']))
        MixedDataEntry.AddBattery(builder, battery_offset)
        MixedDataEntry.AddLocation(builder, location_offset)
        MixedDataEntry.AddNetworkStats(builder, network_offset)
        MixedDataEntry.AddRecentErrors(builder, errors_vector)
        mixed_offsets.append(MixedDataEntry.End(builder))
    MixedDataList.StartEntriesVector(builder, len(mixed_offsets))
    for offset in reversed(mixed_offsets):
        builder.PrependUOffsetTRelative(offset)
    entries_vector = builder.EndVector()
    MixedDataList.Start(builder)
    MixedDataList.AddEntries(builder, entries_vector)
    root = MixedDataList.End(builder)
    builder.Finish(root)
    return builder.Output()

def mixed_deserializer(payload):
    """Provides zero-copy access to a FlatBuffers binary payload as a MixedDataList object."""
    return MixedDataList.MixedDataList.GetRootAsMixedDataList(payload, 0)

# Maps each dataset profile to its specific (serializer, deserializer) tuple
FUNCTIONS = {
    "dense": (dense_serializer, dense_deserializer),
    "sparse": (sparse_serializer, sparse_deserializer),
    "mixed": (mixed_serializer, mixed_deserializer)
}