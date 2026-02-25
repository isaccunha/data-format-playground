import json
import csv
from serializers import bench_json, bench_protobuf, bench_flatbuffers, bench_msgpack, bench_cbor
from core import engine

def main():
    """
    Orchestrates the benchmark execution.
    Loads sample datasets, runs serialization/deserialization tests across 
    multiple formats, and exports the aggregated metrics to a CSV file.
    """
    # Load raw sample datasets
    dense_data = json.load(open("data/dense_sample_data.json"))
    sparse_data = json.load(open("data/sparse_sample_data.json"))
    mixed_data = json.load(open("data/mixed_sample_data.json"))

    # Map dataset profiles to their corresponding data
    data_sample_map = {
        "dense": dense_data,
        "sparse": sparse_data,
        "mixed": mixed_data
    }

    # Map data formats to their respective benchmark modules
    format_map = {
        "JSON": bench_json,
        "PROTOBUF": bench_protobuf,
        "FLATBUFFERS": bench_flatbuffers,
        "MESSAGEPACK": bench_msgpack,
        "CBOR": bench_cbor
    }

    results = []

    # Execute the benchmark suite
    for format_name, module in format_map.items(): 
        for data_sample_name, data_sample in data_sample_map.items():
            serializer_fn, deserializer_fn = module.FUNCTIONS[data_sample_name]
            metrics = engine.run_benchmark(
                data_format_name=format_name,
                data_set_name=data_sample_name,
                data=data_sample,
                serializer=serializer_fn,
                deserializer=deserializer_fn,
                iterations=1000
            )
            results.append(metrics)
            print(f"[{format_name}] {data_sample_name} done!")

    # Export results to a CSV file
    csv_filename = "data/benchmark_results.csv"
    if results:
        headers = results[0].keys()
        with open(csv_filename, 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=headers)
            dict_writer.writeheader()
            dict_writer.writerows(results)
        print(f"\nResults saved in folder 'data' as '{csv_filename}'\n")

if __name__ == "__main__":
    main()