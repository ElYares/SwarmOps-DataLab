from swarmops_optimizer.encoding import (
    build_variables,
    clip_position,
    decode_position,
    encode_config,
)
from swarmops_optimizer.fitness import (
    FitnessSpec,
    MetricRange,
    calculate_fitness,
)
from swarmops_optimizer.pso import (
    EvaluationContext,
    EvaluationOutcome,
    OptimizerConfig,
    PSOOptimizer,
)


class DemoEvaluator:
    def __call__(
        self, config: dict[str, float], context: EvaluationContext
    ) -> EvaluationOutcome:
        fitness = sum(value**2 for value in config.values())
        return EvaluationOutcome(
            metrics={"sphere": fitness},
            fitness_score=fitness,
        )


class OptimizerPlayground:
    def build_variables(self):
        return build_variables(
            {
                "x": {"type": "float", "min": -5.12, "max": 5.12},
                "y": {"type": "float", "min": -5.12, "max": 5.12},
            }
        )

    def run_encoding_demo(self):
        variables = build_variables(
            {
                "cpu_limit": {"type": "float", "min": 0.5, "max": 4.0},
                "workers": {"type": "int", "min": 1, "max": 16},
                "cache_enabled": {"type": "bool"},
                "compression": {
                    "type": "categorical",
                    "values": ["snappy", "zstd", "none"],
                },
            }
        )

        print("\n=== Encoding Demo ===")
        print("decoded:", decode_position([1.75, 7.6, 0.8, 1.2], variables))
        print("clipped:", clip_position([-1.0, 25.0, 5.0, 99.0], variables))

        config = {
            "cpu_limit": 2.0,
            "workers": 4,
            "cache_enabled": True,
            "compression": "none",
        }

        encoded = encode_config(config, variables)
        print("encoded:", encoded)
        print("roundtrip:", decode_position(encoded, variables))

    def run_fitness_demo(self):
        spec = FitnessSpec.from_experiment(
            minimize=["p95_latency_ms", "error_rate"],
            maximize=["requests_per_second"],
            weights={
                "p95_latency_ms": 0.5,
                "error_rate": 0.3,
                "requests_per_second": -0.2,
            },
            metric_ranges={
                "p95_latency_ms": MetricRange(100.0, 500.0),
                "error_rate": MetricRange(0.0, 0.1),
                "requests_per_second": MetricRange(1000.0, 5000.0),
            },
        )

        result = calculate_fitness(
            {
                "p95_latency_ms": 200.0,
                "error_rate": 0.02,
                "requests_per_second": 3000.0,
            },
            spec,
        )

        print("\n=== FITNESS RESULT===")
        print(result.to_dict())

    def build_optimizer(self):
        return PSOOptimizer(
            variables=self.build_variables(),
            config=OptimizerConfig(
                particles=20,
                iterations=30,
                inertia=0.7,
                cognitive=1.5,
                social=1.5,
                seed=42,
            ),
            evaluator=DemoEvaluator(),
        )

    def run_pso_demo(self):
        result = self.build_optimizer().run()
        print("\n=== PSO DEMO ===")
        print("best_fitness:", result.best_fitness)
        print("best_config:", result.best_config)
        print("history_len:", len(result.swarm.history))

    def run(self):
        self.run_encoding_demo()
        self.run_fitness_demo()
        self.run_pso_demo()


if __name__ == "__main__":
    OptimizerPlayground().run()
