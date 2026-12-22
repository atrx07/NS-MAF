# NEXT PHASE REQUIREMENTS

To elevate this prototype to a fully publishable scientific paper, the following engineering tasks must be completed in the next phase:

1. **Live LLM Endpoint Integration:** Replace the simulated `LLMConstraintGenerator` with an actual API call to an LLM (e.g., local Ollama or cloud-based Gemini/Claude) that parses a provided `policy.txt` file and returns the Boolean mask during `env.reset()`.
2. **Full Statistical Runs:** Execute the planned 1,000,000 timestep training runs across 5 random seeds for both B2 and B6.
3. **Automated Graphing:** Write a script utilizing `matplotlib` or `seaborn` to parse the SB3 TensorBoard logs and generate the comparison learning curves showing the impact of action masking on convergence speed.
4. **Action Masking in Probabilities (Optional but Ideal):** Migrate from the current environmental fallback mask (`DeterministicValidatorWrapper`) to `sb3-contrib`'s `MaskablePPO` so the neural network intrinsically learns to assign zero probability to masked actions during backpropagation.