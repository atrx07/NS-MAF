import time
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import numpy as np
import psutil
from stable_baselines3.common.callbacks import BaseCallback

logger = logging.getLogger("NSMAF.Profiler")

@dataclass
class TimingStats:
    count: int = 0
    total_time: float = 0.0
    min_time: float = float("inf")
    max_time: float = 0.0
    records: List[float] = field(default_factory=list)

    def record(self, duration: float):
        self.count += 1
        self.total_time += duration
        if duration < self.min_time:
            self.min_time = duration
        if duration > self.max_time:
            self.max_time = duration
        self.records.append(duration)

    @property
    def mean(self) -> float:
        return self.total_time / self.count if self.count > 0 else 0.0

    @property
    def std(self) -> float:
        if self.count < 2:
            return 0.0
        return float(np.std(self.records))

    @property
    def median(self) -> float:
        if self.count == 0:
            return 0.0
        return float(np.median(self.records))

class PPOTimingCallback(BaseCallback):
    """
    SB3 Callback to precisely measure PPO gradient update (backprop) latency.
    """
    def __init__(self, profiler, verbose=0):
        super().__init__(verbose)
        self.profiler = profiler

    def _on_rollout_start(self) -> None:
        if "ppo_update" in self.profiler.active_timers:
            self.profiler.stop_timer("ppo_update")

    def _on_rollout_end(self) -> None:
        self.profiler.start_timer("ppo_update")

    def _on_step(self) -> bool:
        return True
        
    def _on_training_end(self) -> None:
        if "ppo_update" in self.profiler.active_timers:
            self.profiler.stop_timer("ppo_update")

class TrainingProfiler:
    """
    Detailed instrumentation and profiling for NS-MAF RL loop.
    Instruments:
      - env_reset: CybORG reset latency
      - env_step: CybORG step latency (excluding wrapper constraint overhead)
      - constraint_gen: Complete mask generation latency
      - vertex_ai_inference: Isolated live Vertex AI network call latency
      - ppo_update: Neural network backprop / policy update latency
    Tracks:
      - API call budget and frequency
      - Real-time FPS and throughput
      - CPU & Memory Utilization
      - Token usage metadata
    """
    def __init__(self, api_request_budget: int = 20):
        self.api_request_budget = api_request_budget
        self.api_calls_made = 0
        self.api_successes = 0
        self.api_fallbacks = 0
        self.api_retryable_errors = 0
        self.api_retries = 0
        self.api_budget_exhausted = False
        self.input_tokens = 0
        self.output_tokens = 0
        
        self.stats: Dict[str, TimingStats] = {
            "env_reset": TimingStats(),
            "env_step": TimingStats(),
            "constraint_gen": TimingStats(),
            "vertex_ai_inference": TimingStats(),
            "ppo_update": TimingStats(),
        }
        self.active_timers: Dict[str, float] = {}
        self.start_time = time.perf_counter()
        self.step_count = 0
        self.episode_count = 0
        self.process = psutil.Process()

    def start_timer(self, name: str):
        self.active_timers[name] = time.perf_counter()

    def stop_timer(self, name: str) -> float:
        if name not in self.active_timers:
            return 0.0
        duration = time.perf_counter() - self.active_timers.pop(name)
        if name not in self.stats:
            self.stats[name] = TimingStats()
        self.stats[name].record(duration)
        return duration

    def request_api_call_permission(self) -> bool:
        if self.api_calls_made >= self.api_request_budget:
            if not self.api_budget_exhausted:
                self.api_budget_exhausted = True
                logger.warning(f"[BUDGET EXHAUSTED] Maximum API budget of {self.api_request_budget} calls reached.")
            return False
        self.api_calls_made += 1
        return True

    def log_progress(self, interval_steps: int = 100):
        if self.step_count % interval_steps == 0 and self.step_count > 0:
            elapsed = time.perf_counter() - self.start_time
            fps = self.step_count / elapsed if elapsed > 0 else 0.0
            api_freq = self.api_calls_made / self.step_count if self.step_count > 0 else 0.0
            logger.info(
                f"[PROGRESS] Step: {self.step_count} | Episodes: {self.episode_count} | "
                f"FPS: {fps:.2f} | CPU: {self.process.cpu_percent()}% | API Calls: {self.api_calls_made} | "
                f"Success: {self.api_successes} | Retryable: {self.api_retryable_errors} | Retries: {self.api_retries} | Fallbacks: {self.api_fallbacks}"
            )

    def generate_report(self) -> Dict[str, dict]:
        elapsed = time.perf_counter() - self.start_time
        
        # Calculate exclusive times to eliminate double-counting
        # env_reset wraps constraint_gen. constraint_gen wraps vertex_ai_inference.
        t_reset = self.stats["env_reset"].total_time
        t_cgen = self.stats["constraint_gen"].total_time
        t_vai = self.stats["vertex_ai_inference"].total_time
        
        exclusive_reset = max(0, t_reset - t_cgen)
        exclusive_cgen = max(0, t_cgen - t_vai)
        
        # Estimated cost (based on typical Gemini Pro/Flash Preview pricing per 1M tokens)
        # Using $0.075 / 1M input, $0.30 / 1M output for Flash as a baseline proxy
        cost_est = (self.input_tokens / 1e6) * 0.075 + (self.output_tokens / 1e6) * 0.30

        report = {
            "overall": {
                "elapsed_seconds": elapsed,
                "total_steps": self.step_count,
                "total_episodes": self.episode_count,
                "fps": self.step_count / elapsed if elapsed > 0 else 0.0,
                "cpu_util_percent": self.process.cpu_percent(),
                "mem_util_mb": self.process.memory_info().rss / (1024 * 1024),
                "api_calls_made": self.api_calls_made,
                "api_successes": self.api_successes,
                "api_fallbacks": self.api_fallbacks,
                "api_retryable_errors": self.api_retryable_errors,
                "api_retries": self.api_retries,
                "api_request_budget": self.api_request_budget,
                "api_calls_per_step": self.api_calls_made / self.step_count if self.step_count > 0 else 0.0,
                "input_tokens": self.input_tokens,
                "output_tokens": self.output_tokens,
                "estimated_cost_usd": cost_est
            },
            "timings": {}
        }
        for name, stat in self.stats.items():
            ex_time = stat.total_time
            if name == "env_reset": ex_time = exclusive_reset
            if name == "constraint_gen": ex_time = exclusive_cgen
            
            report["timings"][name] = {
                "count": stat.count,
                "total_time_sec": stat.total_time,
                "exclusive_time_sec": ex_time,
                "mean_sec": stat.mean,
                "std_sec": stat.std,
                "median_sec": stat.median,
                "min_sec": stat.min_time if stat.count > 0 else 0.0,
                "max_sec": stat.max_time,
                "pct_of_elapsed": (ex_time / elapsed * 100) if elapsed > 0 else 0.0,
            }
        return report

    def print_summary_table(self):
        report = self.generate_report()
        o = report["overall"]
        print("\n" + "=" * 90)
        print("                 NS-MAF TRAINING BOTTLENECK PROFILE REPORT                  ")
        print("=" * 90)
        print(f"Total Steps:        {o['total_steps']}")
        print(f"Total Episodes:     {o['total_episodes']}")
        print(f"Elapsed Time:       {o['elapsed_seconds']:.2f} s")
        print(f"Training Throughput:{o['fps']:.2f} steps/second (FPS)")
        print(f"Hardware Util:      CPU: {o['cpu_util_percent']}% | RAM: {o['mem_util_mb']:.1f} MB")
        print(f"API Usage:          {o['api_calls_made']} calls | In: {o['input_tokens']} tkns | Out: {o['output_tokens']} tkns | Cost: ${o['estimated_cost_usd']:.6f}")
        print("-" * 90)
        print(f"{'Component':<20} | {'Count':<6} | {'Excl(ms)':<10} | {'Mean(ms)':<9} | {'Median(ms)':<11} | {'Min-Max(ms)':<16} | {'% Excl Time':<8}")
        print("-" * 90)
        for name, t in report["timings"].items():
            if t["count"] == 0:
                print(f"{name:<20} | {0:<6} | {'N/A':<10} | {'N/A':<9} | {'N/A':<11} | {'N/A':<16} | {0.0:<8.1f}%")
            else:
                excl_ms = t["exclusive_time_sec"] * 1000
                mean_ms = t["mean_sec"] * 1000
                med_ms = t["median_sec"] * 1000
                min_ms = t["min_sec"] * 1000
                max_ms = t["max_sec"] * 1000
                range_str = f"{min_ms:.1f}-{max_ms:.1f}"
                print(f"{name:<20} | {t['count']:<6} | {excl_ms:<10.1f} | {mean_ms:<9.1f} | {med_ms:<11.1f} | {range_str:<16} | {t['pct_of_elapsed']:<8.1f}%")
        print("=" * 90)
