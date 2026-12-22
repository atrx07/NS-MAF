
## APPENDIX A: TAXONOMIC REVIEW OF 75 AI PENTESTING FRAMEWORKS

To substantiate the proposed architecture, an exhaustive empirical review of 75 state-of-the-art open-source autonomous security frameworks was conducted. 

### A.1. Multi-Agent Orchestrators and Swarm Architectures
1. **BaaRai/ARTEX:** ARTEX operates as a Go-based multi-agent system built on a dual-graph architecture (Asset and Exploration graphs) that uses a planner-worker loop to translate high-level goals into execution paths. Its attack domain spans the entire autonomous offensive security lifecycle, leveraging external LLMs like Claude, GPT, or Ollama alongside a custom ToolSet.
2. **oritera/Cairn:** Cairn utilizes a blackboard architecture centered on a shared Fact-Intent Graph, allowing multiple agents to coordinate asynchronously without rigid playbooks. Its primary attack domain is autonomous penetration testing and CTF challenges using coding-focused LLMs like Claude Code.
3. **Sycun/CyberStrikeAI:** Features a client-server architecture where a centralized AI orchestrator manages lightweight, logic-free Go implants. Its attack domain strictly focuses on post-exploitation, automating complex tasks like Kerberoasting and lateral movement via MCP.
4. **GreyDGL/PentestGPT:** Relies on an autonomous agentic pipeline structured around a Pentesting Task Tree (PTT) that maintains a deterministic state to separate strategic reasoning from tactical execution for web and network pentesting.
5. **vxcontrol/pentagi:** Built as a microservices-based platform using a Go backend and a PostgreSQL/pgvector memory store to coordinate a specialized team of delegated AI agents running in Docker sandboxes.
6. **usestrix/strix:** Utilizes a \"Graph of Agents\" multi-agent orchestration system alongside a custom Python sandbox and an HTTP interception proxy. Its attack domain focuses on web applications and APIs, employing both SAST and DAST analysis.
7. **AntiFox-AI/antifox:** Employs a dual-graph architecture composed of a Global Asset Graph and an Exploration Graph with built-in honeypot countermeasures. It generates evidence-rich, human-readable reports featuring full exploit chains.
8. **CyberStrikeus/CyberStrike:** Operates on an agentic AI framework featuring a DSL-based traffic engine called \"Vortex\" and remote execution capabilities via \"Bolt\" covering web, cloud, and internal AD networks.
9. **kuaiyelink/HalberdStrike:** Built on a three-module collaboration architecture handling reasoning, generation, and parsing, managing state via a Penetration Testing Task Tree (PTT) and the UCB1 algorithm for attack step selection.
10. **Armur-Ai/Pentest-Swarm-AI:** A self-hosted platform built on a swarm intelligence architecture where multiple concurrent agents coordinate findings via a shared \"stigmergic blackboard\" to construct verified Proof-of-Concepts.
11. **GH05TCREW/pentestagent:** Hierarchical multi-agent architecture capable of spawning isolated child agents as subordinate MCP servers to delegate subtasks for black-box security testing.
12. **N1nEmAn/sapper-v2:** Leverages the Nüwa agent architecture to orchestrate an autonomous swarm optimized for long-horizon, collaborative attack-defense CTF competitions.
13. **0xSteph/pentest-ai:** Operates as an MCP server that orchestrates over 50 specialized subagents through tiered advisory and active execution workflows for Reconnaissance, Web, Active Directory, and Cloud targets.
14. **JoasASantos/NeuroSploit:** Employs a Rust-based engine with a multi-agent architecture running in parallel to cross-verify findings and minimize false positives during AD evidence chaining and pivot tunneling.
15. **xalgorix/xalgorix:** Self-hosted platform built in Go and TypeScript featuring an independent verification engine to reproduce and prove vulnerabilities before reporting.
16. **SanMuzZzZz/LuaN1aoAgent:** Utilizes a TypeScript-based architecture built on the Pi SDK, dividing operations into distinct Planner, Executor, and Observer roles backed by a graph memory system.
17. **ASCIT31/Dark-Moon:** Docker Compose stack orchestrating one central orchestrator and fifty specialist agents for infrastructure security across web, cloud, AD, and Kubernetes environments.
18. **s0ld13rr/pentestcode:** Multi-agent architecture featuring specialized sub-agents and a strategic Coordinator agent to manage parallel tasks for network penetration testing.
19. **cdxiaodong/cain-agent:** Built on the Claude Agent SDK, utilizing a deterministic attack pipeline governed by strict engineering constraints rather than unguided AI behaviors for cloud environments.
20. **chu0119/Pojun:** Go-based offensive AI framework with integrated C2 infrastructure targeting automated red-teaming, bug bounties, and CTF challenges while enforcing strict safety guardrails.
21. **Yean-Sec/StrikeAgent_AtkBrain-Flash:** Employs a Fractal-Overlay architecture driven by attack graphs to automate offensive operations across red teaming, SRC vulnerability hunting, and CTFs.
22. **FishCodeTech/muteki:** Multi-agent swarm control plane utilizing a custom Zero Context Protocol (ZCP) to manage task dispatching and evidence accumulation.
23. **westonbrown/Cyber-AutoAgent:** Built on the Strands framework using a Think-Act-Reflect metacognitive architecture with swarm intelligence for shared memory across parallel agents.
24. **SHAdd0WTAka/Zen-Ai-Pentest:** Employs a formal state machine and the ReAct pattern to orchestrate a multi-agent pool of 11 specialized personas across 8 dedicated MCP servers.
25. **martian56/redcell:** Built on LangGraph and Docker, utilizing autonomous LLM agents to plan and execute tasks, supporting network pivoting through compromised hosts using chisel SOCKS tunnels.
26. **chainreactors/cyber-harness:** Cross-platform, single-binary Go runtime managing the lifecycle of AI agents via the AIDE intent engineering component and the cstx protocol.
27. **ok-helloworld/vibe-pentest:** Multi-agent parallel execution architecture simulating a human security expert's workflow through specialized sub-agents like injection, API, and auth agents.
28. **yohannesgk/blacksmith:** Hierarchical multi-agent architecture where a central orchestrator delegates long-horizon security tasks to specialized sub-agents handling reconnaissance, scanning, vulnerability analysis, and exploitation.
29. **Monesgoda/AgntX-Hunter:** Multi-agent architecture built upon the OpenCode CLI that orchestrates 17 specialized AI agents to execute evidence-first validation workflows with mandatory HITL reviews.
30. **fzn0x/watchtower:** Python-based core architecture leveraging LangGraph to construct autonomous agentic loops for workflow orchestration and automated web penetration testing.
31. **0x0pointer/agent-smith:** Engineered as an MCP server architecture functioning as an autonomous hacking agent capable of chaining over 35 specialized skills to invent novel attack paths.
32. **webxos/phalanx:** Autonomous swarm intelligence architecture utilizing a T3MP3ST-style 8-operator kill chain managed by a Raptor Loop Engine and a persistent Shadow Graph.
33. **cylabcyberautonomy/Incalmo:** Modular autonomous red-teaming architecture powered by a Python and Celery backend for intelligent network penetration testing.
34. **dbx0/executioner:** Agent-driven architecture maintaining engagement continuity through a shared workspace state, specifically focusing on web app bug bounties with a proxy-capable browser.
35. **Stickman230/claude-pentest:** Native plugin architecture for Claude Code, deploying specialized executor agents through a structured, multi-phase workflow requiring strict human-in-the-loop approval.
36. **nbshenxm/pentest-agent:** LLM-driven framework utilizing a RAG architecture with specialized Reconnaissance, Planning, and Execution agents.
37. **InfSecLabs/PentestAssistant:** Multi-agent architecture featuring Planner, Executor, and Refiner agents relying heavily on function calling and a reranker model to optimize API selection.
38. **lordx64/pentestkit:** Context-accumulating framework utilizing an Orchestrator and a skeptical Verifier agent that demands proof of exploitation, optimized for the XBOW benchmark.
39. **YasodGinige/AutoPentester:** Employs a multi-agent framework comprising specialized roles (Reasoning, Generation, Verification) that utilize a \"Pentest Tree\" for findings-oriented Chain-of-Thought processing.
40. **nishu2402/HEAVEN-Autonomous-Penetration-Testing:** Platform using autonomous AI agents with built-in HTTP clients for no-SDK integration to reason through targets and chain findings into proven attack paths.

### A.2. Application, API, and DAST Agents
41. **KeygraphHQ/Shannon:** Hybrid architecture mapping data flows using multi-stage agentic SAST, followed by live exploitation executed within ephemeral Docker containers.
42. **zakirkun/deep-eye:** Extensible orchestration architecture combining custom plugins and Nuclei-style YAML templates to scan for over 50 vulnerability types.
43. **vigolium/vigolium:** Dual-scan architecture combining a fast, deterministic Go-based pipeline with an agentic mode for high-fidelity web vulnerability scanning.
44. **faizann24/rogue:** Modular architecture comprising a Planner, Scanner, Proxy, and Reporter to automate web vulnerability scanning and eliminate false positives using Playwright.
45. **BugTraceAI/BugTraceAI:** Modular, self-hosted web pentesting suite consisting of a CLI engine, browser-based analyst workspace, and independent API auditing engine.
46. **kpolley/redai:** Terminal-based workbench dividing tasks between scanner agents for threat modeling and validator agents for proving findings in live web and iOS mobile applications.
47. **straylabs-ai/deadend-cli:** Relies on the ADaPT framework to autonomously discover hidden endpoints in SPAs and exploit OWASP Top 10 vulnerabilities locally within sandboxed environments.
48. **ZacharyZcR/SecGPT:** AutoGPT-style orchestrator using a decision-making loop to analyze targets, select security plugins, and execute local functions like automated SQL injections.
49. **matank001/Moxy:** Next-Gen Man-in-the-Middle proxy built on top of `browser-use`, featuring an AI agent that reasons about attack surfaces to drive browser sessions using MITMproxy.
50. **ZackSecurity/Zack-AI-Scanner:** Burp Suite extension implementing a staged LLM pipeline for baseline replay, scope analysis, and payload generation, gated by a strict 95% confidence threshold.
51. **drcrypterdotru/sqlmap-skynet:** Structured as a \"Neural Ops\" workflow, wrapping `sqlmap` with an AI-driven automation layer, FastAPI backend, and MCP server for automated SQL injection testing.
52. **prutxvi/cybersentry:** Implements a ReAct loop architecture to autonomously coordinate security scans and display live reasoning via a Rich-powered terminal interface for ethical website pentesting.

### A.3. Enterprise, Active Directory, and Cloud Emulators
53. **BitterSecurity/Decepticon:** Autonomous red team agent built on Docker Compose focusing on Active Directory exploitation, command and control, and reverse engineering.
54. **capture0x/AdStrike:** Modular, terminal-based framework consolidating AD enumeration and exploitation, targeting Kerberos, ADCS, and NTLM-disabled setups.
55. **andreashappe/Cochise:** Planner-Executor architecture specifically designed for autonomous Microsoft Active Directory (AD) network compromise over SSH.
56. **dreadnode/ares:** Autonomous security operations platform evaluating adversarial red and blue team AI agents within live Active Directory networks, mapping findings to the MITRE ATT&CK framework.
57. **vectra-ai-research/Halberd:** Multi-cloud agentic attack tool targeting environments like AWS, GCP, Microsoft Azure, Entra ID, and Microsoft 365.

### A.4. Human-in-the-Loop (HITL) and Terminal Assistants
58. **elder-plinius/T3MP3ST:** Multi-agent offensive-security framework designed to bolt a \"war machine\" arsenal around existing AI coding agents for CTF solving and smart contract auditing.
59. **sooryathejas/METATRON:** CLI-based assistant operating offline on Parrot OS utilizing an agentic loop to iteratively request tool executions.
60. **Netw0rkNoob/VulnClaw:** Standalone agent utilizing an MCP toolchain and an AgentState evidence memory system with a lightweight correction layer to prevent hallucinated flags.
61. **samugit83/redamon:** Enterprise-grade, multi-tenant platform employing a parallel reconnaissance pipeline to dynamically map attack surfaces into a Neo4j knowledge graph.
62. **PentesterFlow/agent:** TypeScript-based, human-in-the-loop terminal assistant that stores session history and requires manual operator approval for sensitive execution.
63. **pikpikcu/airecon:** Offline-first agent architecture that safely executes operations within an isolated Kali Linux Docker sandbox using local Ollama models.
64. **Lazarus-ai-OSS/clearwing:** Dual-mode orchestration architecture powered by LangGraph to manage ReAct-loop agents targeting memory bugs and N-day exploit development.
65. **yv1ing/Z3r0:** Session-based multi-agent orchestration architecture managed by a FastAPI backend and a React operator console for human-in-the-loop oversight.
66. **FrancescoStabile/numasec:** Terminal-native architecture orchestrating structured workflows from reconnaissance to reporting as an extension for AI CLI agents.
67. **S1N6H/pentest-harness:** Plugin-based AI agent framework built on the Cordis architecture utilizing JSONL and SQLite for durable session persistence in authorized labs.
68. **ARCANGEL0/Mitsu:** Agentic framework featuring an MCP server that connects LLMs to a massive tool catalog while maintaining target intelligence in structured JSON files.
69. **Vasco0x4/AIDA:** Runs Claude Code within ephemeral Docker containers to perform specialized AI chatbot red-teaming for prompt injection or data leaks.
70. **irraz/vulnerator-ai:** Minimalist OODA loop architecture driven by the Hermes Agent and the MCP to directly interface with a Kali Linux container.
71. **osgil-defense/TARS:** AI-agent architecture designed to orchestrate existing security scanners for automated analysis and real-time reactive defense.
72. **pensarai/apex:** Three-layer agent architecture utilizing a foundation harness to manage concurrent threads for live vulnerability research against web and cloud environments via computer-use UI automation.
73. **OTT-Cybersecurity-LLC/lyrie-ai:** Split architecture targeting LLM endpoints with automated attack trees (TAP), prompt refinement (PAIR), and gradient-based suffix attacks (GCG).
74. **KKingZero/Zypheron-CLI:** Go-based TUI streamlining reconnaissance and AI-assisted operator workflows with advanced search dork enhancement.
75. **capture0x/redwitness:** Automated verification architecture mapping every finding to frameworks like OWASP LLM Top 10 to red team LLM applications, RAG pipelines, and autonomous AI agents.