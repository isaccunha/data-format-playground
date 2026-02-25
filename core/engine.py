import time
import tracemalloc

def run_benchmark(data_format_name, data_set_name, data, serializer, deserializer, iterations):
    """
    Executes a benchmark for a specific data format and dataset.
    
    This engine measures the average serialization and deserialization times, 
    peak memory allocations, and the final payload size in bytes across a 
    specified number of iterations.
    
    Args:
        data_format_name (str): The name of the data format (e.g., 'JSON', 'PROTOBUF').
        data_set_name (str): The name of the dataset profile (e.g., 'dense', 'sparse').
        data (dict | list): The raw Python data structure to be serialized.
        serializer (callable): The function responsible for serializing the data.
        deserializer (callable): The function responsible for parsing the payload.
        iterations (int): The number of times to run the test for averaging.
        
    Returns:
        dict: A dictionary containing the averaged benchmark metrics and payload size.
    """
    total_serialize_time = 0
    total_deserialize_time = 0
    total_serialize_memory = 0
    total_deserialize_memory = 0
    payload_size_bytes = 0
    
    for i in range(iterations):
        # Measuring Serialization
        tracemalloc.start()
        start_time = time.perf_counter()
        payload = serializer(data)
        total_serialize_time += (time.perf_counter() - start_time)
        current, peak = tracemalloc.get_traced_memory()
        total_serialize_memory += peak
        tracemalloc.stop()

        # Getting the exact byte size (only on the first iteration)
        if i == 0:
            payload_size_bytes = len(payload)
            
        # Measuring Deserialization
        tracemalloc.start()
        start_time = time.perf_counter()
        deserializer(payload)
        total_deserialize_time += (time.perf_counter() - start_time)
        current, peak = tracemalloc.get_traced_memory()
        total_deserialize_memory += peak
        tracemalloc.stop()

    # Consolidating the averages
    results = {
        "data_format": data_format_name,
        "data_set": data_set_name,
        "avg_serialize_time": total_serialize_time / iterations,
        "avg_deserialize_time": total_deserialize_time / iterations,
        "avg_serialize_memory": total_serialize_memory / iterations,
        "avg_deserialize_memory": total_deserialize_memory / iterations,
        "payload_size": payload_size_bytes
    }
    
    return results