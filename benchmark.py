import gc
import time
import tracemalloc

from mockbase.database import DatabaseInspector
from mockbase.dynamic_generator import DynamicGenerator


def run_benchmark(schema, total_records):

    users = total_records // 5
    products = total_records // 5
    orders = total_records - users - products

    counts = {
        "users": users,
        "products": products,
        "orders": orders
    }

    generator = DynamicGenerator(
        schema,
        seed=42
    )

    gc.collect()

    tracemalloc.start()

    try:
        start_time = time.perf_counter()

        data = generator.generate(counts)

        end_time = time.perf_counter()

        current_memory, peak_memory = (
            tracemalloc.get_traced_memory()
        )

    finally:
        tracemalloc.stop()

    execution_time = end_time - start_time

    actual_records = sum(
        len(records)
        for records in data.values()
    )

    records_per_second = (
        actual_records / execution_time
    )

    peak_memory_mb = peak_memory / (1024 * 1024)

    print("\n========== Benchmark Results ==========")

    print(f"Total records: {actual_records:,}")

    print(
        f"Execution time: {execution_time:.3f} seconds"
    )

    print(
        f"Peak memory: {peak_memory_mb:.2f} MiB"
    )

    print(
        f"Records per second: {records_per_second:,.2f}"
    )

    print("=======================================\n")

    return {
        "records": actual_records,
        "time": execution_time,
        "memory": peak_memory_mb,
        "speed": records_per_second
    }


def main():

    database = DatabaseInspector("sqlite:///mockbase.db")

    try:
        schema = database.get_schema()

        dataset_sizes = [
            1000,
            10000,
            50000,
            100000
        ]

        results = []

        print("\n========== MockBase Benchmark ==========\n")

        for size in dataset_sizes:

            print(f"Generating {size:,} records...\n")

            result = run_benchmark(schema, size)

            results.append(result)

        print("\n========== Performance Summary ==========\n")

        print(
            f"{'Records':<12}"
            f"{'Time (s)':<14}"
            f"{'Memory (MiB)':<16}"
            f"{'Records/sec':<15}"
        )

        print("-" * 57)

        for result in results:

            print(
                f"{result['records']:<12,}"
                f"{result['time']:<14.3f}"
                f"{result['memory']:<16.2f}"
                f"{result['speed']:<15,.2f}"
            )

    finally:
        database.close()


if __name__ == "__main__":
    main()