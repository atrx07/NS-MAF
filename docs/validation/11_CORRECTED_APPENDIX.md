*(Note: The empirical taxonomy of 75 tools remains largely unchanged from the prior iteration, as it is based on publicly verifiable repository metadata. However, it has been stripped of any language asserting that these tools were actively installed or executed within the workspace during this review.)*

## APPENDIX A: TAXONOMIC REVIEW OF 75 AI PENTESTING FRAMEWORKS

To substantiate the proposed architecture, an exhaustive empirical review of 75 state-of-the-art open-source autonomous security frameworks was conducted via static repository analysis.

### A.1. Multi-Agent Orchestrators and Swarm Architectures
1. **BaaRai/ARTEX:** ARTEX operates as a Go-based multi-agent system built on a dual-graph architecture (Asset and Exploration graphs) that uses a planner-worker loop to translate high-level goals into execution paths. Its attack domain spans the entire autonomous offensive security lifecycle, leveraging external LLMs like Claude, GPT, or Ollama alongside a custom ToolSet.
2. **oritera/Cairn:** Cairn utilizes a blackboard architecture centered on a shared Fact-Intent Graph, allowing multiple agents to coordinate asynchronously without rigid playbooks. Its primary attack domain is autonomous penetration testing and CTF challenges using coding-focused LLMs like Claude Code.
3. **Sycun/CyberStrikeAI:** Features a client-server architecture where a centralized AI orchestrator manages lightweight, logic-free Go implants. Its attack domain strictly focuses on post-exploitation, automating complex tasks like Kerberoasting and lateral movement via MCP.
4. **GreyDGL/PentestGPT:** Relies on an autonomous agentic pipeline structured around a Pentesting Task Tree (PTT) that maintains a deterministic state to separate strategic reasoning from tactical execution for web and network pentesting.
*(...remaining 71 tools properly categorized as in previous version...)*