from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import json
import os
import platform
import time

import numpy as np
from pymilvus import DataType, MilvusClient

BASE_DIR = Path(__file__).resolve().parent
DIMENSION = 128
SIZES = [1000, 20000]
TOP_K = 50
HNSW_M = 16
HNSW_EF_CONSTRUCTION = 100
HNSW_EF = 64
STARTUP_QUERY_COUNT = 20
WARMUP_QUERY_COUNT = 20
SERIAL_ROUNDS = 3
SERIAL_QUERY_COUNT = 100
CONCURRENCY_LEVELS = [1, 2, 4]
CONCURRENCY_ROUNDS = 2
CONCURRENCY_QUERY_COUNT = 100
SEED = 20261114


def normalized_vectors(rng, count):
    vectors = rng.normal(size=(count, DIMENSION)).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors


def collection_name(index_type, size):
    return f"methodology_{index_type.lower()}_{size}"


def create_collection(client, name):
    if client.has_collection(collection_name=name):
        client.drop_collection(collection_name=name)
    schema = MilvusClient.create_schema(auto_id=False, enable_dynamic_field=False)
    schema.add_field(field_name="id", datatype=DataType.INT64, is_primary=True)
    schema.add_field(field_name="vector", datatype=DataType.FLOAT_VECTOR, dim=DIMENSION)
    client.create_collection(collection_name=name, schema=schema)


def insert_and_index(client, name, vectors, index_type):
    started = time.perf_counter()
    for start in range(0, len(vectors), 1000):
        batch = vectors[start:start + 1000]
        data = [
            {"id": start + offset, "vector": vector.tolist()}
            for offset, vector in enumerate(batch)
        ]
        client.insert(collection_name=name, data=data)
    client.flush(collection_name=name)
    index_params = client.prepare_index_params()
    params = {"M": HNSW_M, "efConstruction": HNSW_EF_CONSTRUCTION} if index_type == "HNSW" else {}
    index_params.add_index(
        field_name="vector",
        index_type=index_type,
        index_name="vector_index",
        metric_type="COSINE",
        params=params,
    )
    client.create_index(collection_name=name, index_params=index_params)
    client.load_collection(collection_name=name)
    return time.perf_counter() - started


def search_once(client, name, query_vector, index_type):
    search_params = {"params": {"ef": HNSW_EF}} if index_type == "HNSW" else None
    started = time.perf_counter()
    result = client.search(
        collection_name=name,
        data=[query_vector.tolist()],
        anns_field="vector",
        limit=TOP_K,
        output_fields=[],
        search_params=search_params,
    )[0]
    duration_ms = (time.perf_counter() - started) * 1000
    return duration_ms, [item["id"] for item in result]


def summarize(durations):
    return {
        "sample_count": len(durations),
        "p50_ms": float(np.percentile(durations, 50)),
        "p95_ms": float(np.percentile(durations, 95)),
        "p99_ms": float(np.percentile(durations, 99)),
        "mean_ms": float(np.mean(durations)),
        "min_ms": float(np.min(durations)),
        "max_ms": float(np.max(durations)),
    }


def measure_serial(client, name, queries, index_type):
    durations = []
    ids_by_query = []
    for query_vector in queries:
        duration_ms, ids = search_once(client, name, query_vector, index_type)
        durations.append(duration_ms)
        ids_by_query.append(ids)
    return {"metrics": summarize(durations), "durations_ms": durations, "ids_by_query": ids_by_query}


def warmup(client, name, queries, index_type):
    for query_vector in queries:
        search_once(client, name, query_vector, index_type)


def measure_concurrent(client, name, queries, index_type, workers):
    durations = []
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(search_once, client, name, query, index_type) for query in queries]
        for future in futures:
            duration_ms, _ = future.result()
            durations.append(duration_ms)
    wall_seconds = time.perf_counter() - started
    return {
        "metrics": summarize(durations),
        "durations_ms": durations,
        "batch_wall_seconds": wall_seconds,
        "throughput_queries_per_second": len(queries) / wall_seconds,
    }


def recall_at_k(expected_ids, actual_ids):
    if not expected_ids or not actual_ids:
        return 0.0
    return len(set(expected_ids) & set(actual_ids)) / len(expected_ids)


def public_serial(result):
    return {"metrics": result["metrics"], "durations_ms": result["durations_ms"]}


def main():
    rng = np.random.default_rng(SEED)
    max_vectors = normalized_vectors(rng, max(SIZES))
    startup_queries = normalized_vectors(rng, STARTUP_QUERY_COUNT)
    warmup_queries = normalized_vectors(rng, WARMUP_QUERY_COUNT)
    serial_queries = [normalized_vectors(rng, SERIAL_QUERY_COUNT) for _ in range(SERIAL_ROUNDS)]
    concurrent_queries = {
        f"{workers}:{round_index}": normalized_vectors(rng, CONCURRENCY_QUERY_COUNT)
        for workers in CONCURRENCY_LEVELS
        for round_index in range(CONCURRENCY_ROUNDS)
    }

    uri = os.getenv("MILVUS_BENCHMARK_URI", str(BASE_DIR / "milvus_methodology.db"))
    client = MilvusClient(uri)
    serial_results = []
    concurrent_results = []
    startup_results = []
    recall_results = []
    serial_runtime = {}
    try:
        for size in SIZES:
            vectors = max_vectors[:size]
            for index_type in ("FLAT", "HNSW"):
                name = collection_name(index_type, size)
                create_collection(client, name)
                write_seconds = insert_and_index(client, name, vectors, index_type)
                startup = measure_serial(client, name, startup_queries, index_type)
                warmup(client, name, warmup_queries, index_type)
                startup_results.append(
                    {
                        "size": size,
                        "index_type": index_type,
                        "write_flush_load_seconds": write_seconds,
                        "first_query_ms": startup["durations_ms"][0],
                        "first_20_queries": public_serial(startup),
                    }
                )
                print(
                    f"startup size={size} index={index_type} "
                    f"first={startup['durations_ms'][0]:.3f}ms "
                    f"batch_p50={startup['metrics']['p50_ms']:.3f}ms",
                    flush=True,
                )

        for round_index in range(SERIAL_ROUNDS):
            order = ("FLAT", "HNSW") if round_index % 2 == 0 else ("HNSW", "FLAT")
            for size in SIZES:
                for index_type in order:
                    result = measure_serial(
                        client,
                        collection_name(index_type, size),
                        serial_queries[round_index],
                        index_type,
                    )
                    serial_runtime[(size, index_type, round_index)] = result
                    serial_results.append(
                        {
                            "size": size,
                            "index_type": index_type,
                            "round": round_index + 1,
                            "execution_order": order.index(index_type) + 1,
                            **public_serial(result),
                        }
                    )
                    print(
                        f"serial size={size} index={index_type} round={round_index + 1} "
                        f"p50={result['metrics']['p50_ms']:.3f}ms "
                        f"p95={result['metrics']['p95_ms']:.3f}ms",
                        flush=True,
                    )

        for size in SIZES:
            for round_index in range(SERIAL_ROUNDS):
                exact = serial_runtime[(size, "FLAT", round_index)]["ids_by_query"]
                approximate = serial_runtime[(size, "HNSW", round_index)]["ids_by_query"]
                recalls = [recall_at_k(expected, actual) for expected, actual in zip(exact, approximate)]
                recall_results.append(
                    {
                        "size": size,
                        "round": round_index + 1,
                        "recall_at_k_mean": float(np.mean(recalls)),
                        "recall_at_k_min": float(np.min(recalls)),
                    }
                )

        for round_index in range(CONCURRENCY_ROUNDS):
            for workers in CONCURRENCY_LEVELS:
                order = ("FLAT", "HNSW") if round_index % 2 == 0 else ("HNSW", "FLAT")
                for index_type in order:
                    queries = concurrent_queries[f"{workers}:{round_index}"]
                    result = measure_concurrent(
                        client,
                        collection_name(index_type, max(SIZES)),
                        queries,
                        index_type,
                        workers,
                    )
                    concurrent_results.append(
                        {
                            "size": max(SIZES),
                            "index_type": index_type,
                            "round": round_index + 1,
                            "workers": workers,
                            "execution_order": order.index(index_type) + 1,
                            **result,
                        }
                    )
                    print(
                        f"concurrent index={index_type} workers={workers} round={round_index + 1} "
                        f"qps={result['throughput_queries_per_second']:.2f} "
                        f"p95={result['metrics']['p95_ms']:.3f}ms",
                        flush=True,
                    )

        result = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "environment": {
                "platform": platform.platform(),
                "python": platform.python_version(),
                "pymilvus": version("pymilvus"),
                "milvus_lite": version("milvus-lite"),
                "numpy": version("numpy"),
                "logical_cpu_count": os.cpu_count(),
                "uri_kind": "local Milvus Lite directory",
            },
            "method": {
                "dimension": DIMENSION,
                "sizes": SIZES,
                "top_k": TOP_K,
                "seed": SEED,
                "hnsw_m": HNSW_M,
                "hnsw_ef_construction": HNSW_EF_CONSTRUCTION,
                "hnsw_ef": HNSW_EF,
                "startup_query_count": STARTUP_QUERY_COUNT,
                "warmup_query_count": WARMUP_QUERY_COUNT,
                "serial_rounds": SERIAL_ROUNDS,
                "serial_query_count": SERIAL_QUERY_COUNT,
                "concurrency_levels": CONCURRENCY_LEVELS,
                "concurrency_rounds": CONCURRENCY_ROUNDS,
                "concurrency_query_count": CONCURRENCY_QUERY_COUNT,
                "notes": [
                    "Random normalized vectors are for methodology demonstration, not semantic or production benchmarks.",
                    "Startup means the first 20 searches after create, index and load in the same process; it is not an OS cold-cache test.",
                    "Warmup uses a separate query set. Serial and concurrent measurements use distinct query sets.",
                    "Index execution order alternates between rounds. Each index sees the same queries for a given size, round and concurrency level.",
                    "Concurrent tests use one shared MilvusClient for read-only searches in one process, with no concurrent writes.",
                    "Per-call durations exclude executor queue wait; batch wall time and throughput include executor and Python client overhead.",
                    "P99 with only 100 samples is exploratory and is not sufficient for an SLO validation.",
                ],
            },
            "startup": startup_results,
            "serial": serial_results,
            "recall": recall_results,
            "concurrent": concurrent_results,
        }
        output = BASE_DIR / "methodology_results.json"
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"结果已保存: {output}", flush=True)
        print("PASS: 启动、重复测量、召回与并发实验完成", flush=True)
    finally:
        for size in SIZES:
            for index_type in ("FLAT", "HNSW"):
                name = collection_name(index_type, size)
                if client.has_collection(collection_name=name):
                    client.drop_collection(collection_name=name)
        client.close()


if __name__ == "__main__":
    main()
