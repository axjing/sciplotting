# Archetype: Agent Orchestration & Execution Loops (`agent-orchestration`)

## When to Use
Visualizing autonomous coding/research agents, ReAct planning-execution loops, multi-agent coordinator-worker swarms, tool-use sandboxes, or RAG retrieval-rerank pipelines.

## Layout Grammar
- **Control Plane vs Execution Plane**:
  - Top/Left: `Coordinator / Policy LLM` (Reasoning, Planning, Memory Context).
  - Center: `Tool Router & Guardrails` (Schema Validation, Permission Gate).
  - Bottom/Right: `Isolated Execution Sandbox` (Code Interpreter, Web Search, Repo Workspace, Vector Store).
- **Explicit Feedback Arc**: Clear curved or orthogonal return arrow from `Observation / Test Result` back to `Policy Context`, annotated with termination guard (`max_steps` / `GOAL_COMPLETE`).
- **Security / Trust Boundary**: Dashed boundary separating untrusted tool outputs or external web from core state.
