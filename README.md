# Data Format Playground: IoT

A benchmark experiment evaluating multiple data serialization formats, comparing payload size, processing speed (serialization/deserialization), and memory allocation. This project is specifically designed to simulate real-world IoT payloads through synthetic data generation.

## Formats Evaluated

* **JSON:** The ubiquitous text-based standard. Used as the baseline. It is human-readable and highly flexible but suffers from large payload sizes and slow parsing times.
* **Protocol Buffers (Protobuf):** Google's widely used binary format. It relies on strict schemas (`.proto`), offering highly compressed payloads and fast processing, but lacks dynamic flexibility.
* **FlatBuffers:** Another Google binary format, but optimized for *zero-copy* deserialization. It allows accessing serialized data without unpacking it first, leading to virtually zero parsing time and minimal memory overhead.
* **MessagePack:** A schema-less binary serialization format. It acts as a drop-in replacement for JSON, providing significant compression without the need to pre-compile contracts.
* **CBOR (Concise Binary Object Representation):** An IETF standard (RFC 8949) schema-less binary format, highly optimized for constrained IoT nodes and low-bandwidth environments.

## Datasets
The benchmark runs across three distinct data profiles, generated synthetically to represent 10,000 entries of realistic IoT workloads:
1.  **Dense Data:** A flat, continuous array of numerical data with no null values. Designed to mock high-frequency IoT data streams.
2.  **Sparse Data:** A highly horizontal, nested structure where many fields are frequently omitted or null. Designed to mock event-driven IoT sensor reporting.
3.  **Mixed/Hierarchical Data:** Deeply nested structures containing a mix of data types (strings, booleans, nested arrays, and floats). Designed to mock complex IoT asset states.

---

## Project Architecture

The repository is structured to separate the data generation, the benchmark engine, and the visualization tools.

```mermaid
graph TD
    subgraph Data Generation
    A[generate_mock_data.py] -->|Generates 10k entries| B[(data/*.json)]
    end

    subgraph Schema Compilation
    S[schemas/*.proto & *.fbs] -->|protoc / flatc| G[generated/]
    end

    subgraph Benchmark Execution
    B --> M[main.py]
    G --> SER[serializers/]
    SER --> M
    E[core/engine.py] -.->|Measures RAM & CPU| M
    end

    subgraph Visualization
    M -->|Exports| CSV[(data/benchmark_results.csv)]
    CSV --> P[plot_results.py]
    P -->|Renders| IMG[images/*.png]
    end
```

### Code Structure

- `core/`: Contains `engine.py`, the core benchmark loop that uses `time.perf_counter()` and `tracemalloc` for high-precision measurement.
- `data/`: Stores the generated JSON datasets and the output `benchmark_results.csv`.
- `generated/`: Auto-generated Python classes built by the `protoc` and `flatc` compilers.
- `images/`: Output directory for the generated Matplotlib charts.
- `schemas/`: The raw contract definitions (`.proto` for Protobuf and `.fbs` for FlatBuffers).
- `serializers/`: Python modules mapping the logic to serialize and deserialize each specific format.
- `generate_mock_data.py`: A seeder script that builds massive mock datasets for stress testing.
- `main.py`: The orchestrator that runs the entire benchmark suite.
- `plot_results.py`: Reads the CSV results and generates styled, dark-themed charts.

### How Data and Graphs Are Generated
To ensure statistical significance and avoid OS-level noise, the benchmark relies on heavy workloads rather than small payloads.

1. **Data Generation:** Running `generate_mock_data.py` creates JSON payloads containing 10,000 entries per scenario. This pushes the files into the Megabyte range, forcing the CPU and RAM to do substantial work.

2. **Execution:** `main.py` runs each format through 1,000 iterations over these massive datasets, averaging the results and saving them to a CSV file.

3. **Visualization:** `plot_results.py` uses `pandas` and `matplotlib` to parse the CSV. It automatically converts raw byte allocations to Megabytes (MB) and seconds to Milliseconds (ms) to ensure the charts are highly readable.

---

## Benchmark Results

### Hardware Setup: 
- **Machine:** Acer TravelMate (Windows 11 64-bit)
- **CPU:** 13th Gen Intel Core i7-1355U (1.70 GHz)
- **RAM:** 16.0 GB
- **Execution:** Single-threaded, standard Python execution (10,000 entries per payload, 1,000 iterations per test).


### Scenario 1: Dense Data
* **Payload Size (MB):** ![Dense Payload Size](./images/dense_payload_size.png)
* **Serialization Time (ms):** ![Dense Serialization Time](./images/dense_avg_serialize_time.png)
* **Deserialization Time (ms):** ![Dense Deserialization Time](./images/dense_avg_deserialize_time.png)
* **Peak Memory Allocation - Serialization (MB):** ![Dense Peak Memory Allocation - Serialize](./images/dense_avg_serialize_memory.png)
* **Peak Memory Allocation - Deserialization (MB):** ![Dense Peak Memory Allocation - Deserialize](./images/dense_avg_deserialize_memory.png)

### Scenario 2: Sparse Data
* **Payload Size (MB):** ![Sparse Payload Size](./images/sparse_payload_size.png)
* **Serialization Time (ms):** ![Sparse Serialization Time](./images/sparse_avg_serialize_time.png)
* **Deserialization Time (ms):** ![Sparse Deserialization Time](./images/sparse_avg_deserialize_time.png)
* **Peak Memory Allocation - Serialization (MB):** ![Sparse Peak Memory Allocation - Serialize](./images/sparse_avg_serialize_memory.png)
* **Peak Memory Allocation - Deserialization (MB):** ![Sparse Peak Memory Allocation - Deserialize](./images/sparse_avg_deserialize_memory.png)

### Scenario 3: Mixed/Hierarchical Data
* **Payload Size (MB):** ![Mixed Payload Size](./images/mixed_payload_size.png)
* **Serialization Time (ms):** ![Mixed Serialization Time](./images/mixed_avg_serialize_time.png)
* **Deserialization Time (ms):** ![Mixed Deserialization Time](./images/mixed_avg_deserialize_time.png)
* **Peak Memory Allocation - Serialization (MB):** ![Mixed Peak Memory Allocation - Serialize](./images/mixed_avg_serialize_memory.png)
* **Peak Memory Allocation - Deserialization (MB):** ![Mixed Peak Memory Allocation - Deserialize](./images/mixed_avg_deserialize_memory.png)

---


## Final Analysis & Conclusions

Based on the 10,000-entry workload benchmarks, several absolute computational behaviors were proven:

### Objective Performance
1. **The "Zero-Copy" Magic of FlatBuffers:**
FlatBuffers delivered unparalleled deserialization speeds, clocking in at ~0.01 milliseconds across all scenarios, while consuming a flat 312 Bytes of RAM during the read process. This mathematically proves its architectural claim: it does not parse data; it merely points to the memory buffer. However, writing (serializing) this buffer bottom-up in Python is highly inefficient, taking nearly 1 full second for the mixed dataset.

2. **Bandwidth Supremacy of Protobuf:**
Protobuf is the absolute winner for network-constrained environments. By stripping string keys and relying on the `.proto` contract, it reduced the Mixed JSON payload from 3.82 MB down to a mere 1.18 MB (a ~69% reduction). It also maintained incredibly low deserialization times (~1.7 ms) and virtually zero RAM footprint (104 Bytes).

3. **The RAM Cost of Schema-less Formats:**
While MessagePack and CBOR provide excellent drop-in replacements for JSON with decent compression (down to ~3.11 MB for mixed data), they are highly demanding on hardware during deserialization. Parsing the 3.11 MB CBOR mixed payload required expanding the RAM footprint to over 26 Megabytes to instantiate dynamic Python dictionaries and objects. This poses a severe Out-Of-Memory (OOM) risk for constrained edge devices.

4. **MessagePack's Write Speed:**
For pure serialization speed, MessagePack outperformed all binary formats, taking only ~12.8 ms to serialize the complex mixed dataset (compared to Protobuf's 121 ms and JSON's 298 ms), making it an excellent choice for fire-and-forget data ingestion where the receiver has plenty of memory to parse it later.


### Architecture & Flexibility (Subjective Takeaways)
While formats like Protobuf and FlatBuffers offer incredible performance and bandwidth optimization, they shift a significant cognitive and operational cost to the development phase. Maintaining strict `.proto` or `.fbs` schemas requires rigorous version control and coordinated CI/CD pipelines to ensure all devices and microservices are using the exact same data contracts. This tight coupling introduces inflexibility to the system; adding a single new sensor field requires updating, recompiling, and redeploying the schema across the entire architecture.

On the other hand, schema-less formats like JSON, MessagePack, and CBOR shine in dynamic, rapidly evolving environments. They allow developers to push updates or introduce new data structures instantly, without breaking existing contracts. This makes them highly valuable when development velocity and system adaptability are prioritized over extracting every last drop of hardware and network efficiency.

---

## How to Run

### Prerequisites
1.  Install the [protoc](https://github.com/protocolbuffers/protobuf/releases) compiler.
2.  Install the [flatc](https://github.com/google/flatbuffers/releases) compiler.
3.  Install the required Python dependencies:

```bash
pip install protobuf flatbuffers msgpack cbor2 pandas matplotlib
```

4. Compile Schemas
Navigate to the `schemas/` directory and compile the definitions:
```bash
cd schemas

# Compile Protobuf schemas
protoc --python_out=../generated/protobuf dense_sample_data.proto
protoc --python_out=../generated/protobuf sparse_sample_data.proto
protoc --python_out=../generated/protobuf mixed_sample_data.proto

# Compile FlatBuffers schemas
flatc -o ../generated/flatbuffers --python dense_sample_data.fbs
flatc -o ../generated/flatbuffers --python sparse_sample_data.fbs
flatc -o ../generated/flatbuffers --python mixed_sample_data.fbs

cd ..
```

5. Generate Data and Run the Benchmark
Execute the seeder, the engine, and the plotter in sequence:
```bash
# Generate 10k entry mock payloads
python generate_mock_data.py

# Run the benchmark engine
python main.py

# Generate the performance graphs
python plot_results.py
```