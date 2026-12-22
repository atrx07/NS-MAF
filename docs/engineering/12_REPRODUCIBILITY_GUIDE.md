# REPRODUCIBILITY GUIDE

To reproduce the experiments locally:

1. **Environment Setup:**
   ```bash
   pip install stable-baselines3 torch shimmy gym==0.26.2
   ```

2. **Install CybORG:**
   ```bash
   git clone https://github.com/cage-challenge/CybORG.git
   cd CybORG
   pip install -e .
   ```

3. **Run Baselines:**
   * Random Agent: `python scripts/run_baselines.py`
   * Standard PPO: `python src/policies/baseline_ppo.py`
   * NS-MAF Constrained PPO: `python src/policies/nsmaf_ppo.py`

4. **Directory Structure:**
   Trained models will be automatically saved to `results/processed/`. The `src/` directory contains all wrapper logic necessary for CybORG compatibility with modern SB3 stacks.