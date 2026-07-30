#!/usr/bin/env python3
"""Parallel Optuna workers for multi-GPU Lumiere nodes (e.g. 4x L40S).

Each worker process sees exactly one GPU via ``CUDA_VISIBLE_DEVICES`` (must be set
before TensorFlow import). Workers share one SQLite study; the launcher writes
``optuna_best_hparams.json`` after all workers finish.

Example (from ``backend/training_scripts`` on gpu-24c-l40s-4g)::

    python optuna_parallel_runner.py \\
      --n-trials 20 \\
      --n-gpus 4 \\
      --storage sqlite:///../models/optuna_run005.db \\
      --study-name run005_class07_focus \\
      --seed 1337
"""

from __future__ import annotations

import argparse
import logging
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from config import LOGS_DIR, MODELS_DIR, TRAINING_SEED  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ParallelOptunaConfig:
    """Launcher settings for a multi-GPU Optuna study."""

    n_trials: int
    n_gpus: int
    storage: str
    study_name: str
    seed: int
    log_dir: Path

    def trials_per_worker(self) -> list[int]:
        base, rem = divmod(self.n_trials, self.n_gpus)
        return [base + (1 if i < rem else 0) for i in range(self.n_gpus)]


class ParallelOptunaWorker:
    """Runs a slice of trials on the single GPU visible to this process."""

    def __init__(
        self,
        *,
        n_trials: int,
        storage: str,
        study_name: str,
        seed: int,
        worker_id: int,
    ) -> None:
        self._n_trials = n_trials
        self._storage = storage
        self._study_name = study_name
        self._seed = seed
        self._worker_id = worker_id

    def run(self) -> int:
        from tune_optuna import run_hyperparameter_search

        visible = os.environ.get("CUDA_VISIBLE_DEVICES", "")
        logger.info(
            "Worker %s starting: n_trials=%s CUDA_VISIBLE_DEVICES=%s storage=%s",
            self._worker_id,
            self._n_trials,
            visible,
            self._storage,
        )
        if self._n_trials <= 0:
            logger.info("Worker %s has zero trials; exiting.", self._worker_id)
            return 0
        try:
            ok = run_hyperparameter_search(
                self._n_trials,
                storage=self._storage,
                study_name=self._study_name,
                seed=self._seed,
                save_best=False,
            )
        except Exception:
            logger.exception("Worker %s crashed.", self._worker_id)
            return 1
        return 0 if ok else 1


class ParallelOptunaLauncher:
    """Spawns one Optuna worker subprocess per GPU, then finalizes best hparams."""

    def __init__(self, config: ParallelOptunaConfig) -> None:
        self._config = config

    def run(self) -> int:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        self._config.log_dir.mkdir(parents=True, exist_ok=True)

        storage = self._resolve_storage_url(self._config.storage)
        self._bootstrap_study(storage)

        allocations = self._config.trials_per_worker()
        logger.info(
            "Launching %s GPU workers for %s total trials (%s); study=%s storage=%s",
            self._config.n_gpus,
            self._config.n_trials,
            allocations,
            self._config.study_name,
            storage,
        )

        processes: list[subprocess.Popen[str]] = []
        log_handles: list = []
        try:
            for gpu_id, n_trials in enumerate(allocations):
                log_path = self._config.log_dir / f"optuna_worker_gpu{gpu_id}.log"
                handle = open(log_path, "w", encoding="utf-8")
                log_handles.append(handle)
                env = os.environ.copy()
                env["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
                env.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
                env.setdefault("XLA_FLAGS", "--xla_gpu_autotune_level=0")
                cmd = [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--worker",
                    "--worker-id",
                    str(gpu_id),
                    "--n-trials",
                    str(n_trials),
                    "--storage",
                    storage,
                    "--study-name",
                    self._config.study_name,
                    "--seed",
                    str(self._config.seed),
                ]
                logger.info(
                    "Spawn GPU %s -> %s trials; log=%s",
                    gpu_id,
                    n_trials,
                    log_path,
                )
                processes.append(
                    subprocess.Popen(
                        cmd,
                        cwd=str(_SCRIPT_DIR),
                        env=env,
                        stdout=handle,
                        stderr=subprocess.STDOUT,
                        text=True,
                    )
                )

            exit_codes = self._wait(processes)
        finally:
            for handle in log_handles:
                handle.flush()
                handle.close()

        if any(code != 0 for code in exit_codes):
            logger.error("One or more workers failed: exit_codes=%s", exit_codes)
            logger.error(
                "Inspect worker logs under %s (tail optuna_worker_gpu*.log)",
                self._config.log_dir,
            )
            return 1

        return self._finalize(storage)

    @staticmethod
    def _resolve_storage_url(storage: str) -> str:
        if not storage.startswith("sqlite:///"):
            return storage
        raw_path = storage.removeprefix("sqlite:///")
        if raw_path == ":memory:" or raw_path.startswith("//"):
            return storage
        path = Path(raw_path)
        abs_path = path.resolve() if path.is_absolute() else (_SCRIPT_DIR / path).resolve()
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{abs_path}"

    def _bootstrap_study(self, storage: str) -> None:
        """Create the shared study once before workers attach (avoids create races)."""
        from tune_optuna import load_study

        load_study(
            storage=storage,
            study_name=self._config.study_name,
            seed=self._config.seed,
        )
        logger.info("Bootstrapped shared Optuna study %s", self._config.study_name)

    def _wait(self, processes: list[subprocess.Popen[str]]) -> list[int]:
        codes: list[int] = [-1] * len(processes)
        while True:
            alive = 0
            for i, proc in enumerate(processes):
                if codes[i] != -1:
                    continue
                ret = proc.poll()
                if ret is None:
                    alive += 1
                else:
                    codes[i] = int(ret)
                    logger.info("Worker GPU %s exited with code %s", i, ret)
            if alive == 0:
                break
            time.sleep(30)
            logger.info(
                "Parallel Optuna in progress: %s/%s workers still running",
                alive,
                len(processes),
            )
        return codes

    def _finalize(self, storage: str) -> int:
        from tune_optuna import finalize_best_hparams, load_study

        study = load_study(
            storage=storage,
            study_name=self._config.study_name,
            seed=self._config.seed,
        )
        n_complete = len(
            [t for t in study.trials if t.state.name == "COMPLETE" and t.value is not None]
        )
        logger.info(
            "Study %s has %s completed trial(s); finalizing best hparams.",
            self._config.study_name,
            n_complete,
        )
        if n_complete <= 0:
            logger.error("No completed trials in study; cannot finalize.")
            return 1
        return 0 if finalize_best_hparams(study) else 1


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Multi-GPU parallel Optuna launcher for AR-DermX Run 005.",
    )
    parser.add_argument(
        "--worker",
        action="store_true",
        help="Internal: run as a single-GPU worker (set CUDA_VISIBLE_DEVICES in parent).",
    )
    parser.add_argument("--worker-id", type=int, default=0)
    parser.add_argument("--n-trials", type=int, default=20)
    parser.add_argument("--n-gpus", type=int, default=4)
    parser.add_argument(
        "--storage",
        type=str,
        default="sqlite:///../models/optuna_run005.db",
    )
    parser.add_argument("--study-name", type=str, default="run005_class07_focus")
    parser.add_argument("--seed", type=int, default=TRAINING_SEED)
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=LOGS_DIR / "optuna_parallel_run005",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.worker:
        worker = ParallelOptunaWorker(
            n_trials=max(0, int(args.n_trials)),
            storage=args.storage,
            study_name=args.study_name,
            seed=int(args.seed),
            worker_id=int(args.worker_id),
        )
        return worker.run()

    n_gpus = max(1, int(args.n_gpus))
    n_trials = max(1, int(args.n_trials))
    config = ParallelOptunaConfig(
        n_trials=n_trials,
        n_gpus=n_gpus,
        storage=args.storage,
        study_name=args.study_name,
        seed=int(args.seed),
        log_dir=Path(args.log_dir),
    )
    return ParallelOptunaLauncher(config).run()


if __name__ == "__main__":
    raise SystemExit(main())
