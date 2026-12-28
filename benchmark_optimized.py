import gc
import time
import tracemalloc

from pathlib import Path

from mockbase.database import DatabaseInspector
from mockbase.dynamic_generator import DynamicGenerator


def run_benchmark(
    schema,
    total_records,
    batch_size=1000
):

    parent_count = total_records // 5

    counts = {
        "users": parent_count,
        "products": parent_count,
        "orders": total_records - 2 * parent_count
    }

    generator = DynamicGenerator(
        schema,
        seed=42
    )

    actual = dict.fromkeys(counts, 0)

    batches = 0

    gc.collect()

    tracemalloc.start()

    try:

        start = time.perf_counter()

        if batch_size is None:

            data = generator.generate(counts)

            actual = {
                table: len(rows)
                for table, rows in data.items()
            }

        else:

            for table, batch in generator.generate_batches(
                counts,
                batch_size
            ):

                actual[table] += len(batch)

                batches += 1

                del batch

        elapsed = time.perf_counter() - start

        _, peak = tracemalloc.get_traced_memory()

    finally:
        tracemalloc.stop()

    if actual != counts:

        raise RuntimeError(
            f"Expected {counts}, got {actual}"
        )

    return {
        "records": total_records,
        "time": elapsed,
        "memory": peak / (1024 * 1024),
        "speed": total_records / elapsed,
        "batches": batches
    }


def main():

    if not Path("mockbase.db").is_file():

        raise SystemExit(
            "Run python setup_database.py first."
        )

    database = DatabaseInspector(
        "sqlite:///mockbase.db"
    )

    try:

        schema = database.get_schema()

        if set(schema) != {
            "users",
            "products",
            "orders"
        }:

            raise SystemExit(
                "This benchmark requires the "
                "sample e-commerce database."
            )

        print("\n========== MockBase Benchmark ==========\n")

        print("Batch size: 1,000")
        print("Seed: 42")
        print("Benchmark: Generation only\n")

        sizes = [
            1000,
            10000,
            50000,
            100000
        ]

        results = []

        for size in sizes:

            print(f"Benchmarking {size:,} records...")

            full = run_benchmark(
                schema,
                size,
                batch_size=None
            )

            batched = run_benchmark(
                schema,
                size,
                batch_size=1000
            )

            memory_reduction = (
                1 - batched["memory"] / full["memory"]
            ) * 100

            speed_improvement = (
                batched["speed"] / full["speed"] - 1
            ) * 100

            results.append({
                "records": size,
                "full": full,
                "batched": batched,
                "memory_reduction": memory_reduction,
                "speed_improvement": speed_improvement
            })

        print("\n========== Performance Summary ==========\n")

        print(
            f"{'Records':<12}"
            f"{'Mode':<12}"
            f"{'Time (s)':<12}"
            f"{'Memory MiB':<15}"
            f"{'Records/sec':<15}"
            f"{'Batches':<10}"
        )

        print("-" * 76)

        for result in results:

            for mode in ("full", "batched"):

                stats = result[mode]

                print(
                    f"{stats['records']:<12,}"
                    f"{mode:<12}"
                    f"{stats['time']:<12.3f}"
                    f"{stats['memory']:<15.2f}"
                    f"{stats['speed']:<15,.2f}"
                    f"{stats['batches']:<10}"
                )

            print("-" * 76)

        print("\n========== Optimization Results ==========\n")

        for result in results:

            print(f"Records: {result['records']:,}")

            print(
                f"Memory reduction: "
                f"{result['memory_reduction']:.2f}%"
            )

            print(
                f"Speed improvement: "
                f"{result['speed_improvement']:.2f}%"
            )

            print()

        print("Benchmark completed successfully.")

    finally:
        database.close()


if __name__ == "__main__":
    main()