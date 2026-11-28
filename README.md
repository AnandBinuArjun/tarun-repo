# AIPT-RF
Research software for comparing manual evidence assessment with Random Forest, neural network and local LLM methods. This is a specification, not a trained system.
## Start
Read MASTER_PROMPT.md and AGENTS.md; approve RESEARCH_METHODOLOGY.md before collecting data. Implement the CLI and models before the optional dashboard. Use Python 3.11, a virtual environment and pinned dependencies. Proposed commands (to be implemented): `aipt import`, `aipt split`, `aipt train --model forest`, `aipt train --model neural`, `aipt predict --model rag`, `aipt evaluate`, `aipt export`. All commands operate on local authorised evidence. See DEPLOYMENT.md for setup.
