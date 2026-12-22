# AGENTIC AI

Proposed folder structure 

Agentic AI/
│
├── backend/
│   ├── main.py
│   ├── config.py
│   │
│   ├── integrations/
│   │   ├── __init__.py
│   │   ├── github_client.py
│   │   └── git_client.py
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── repository_tools.py
│   │   ├── file_tools.py
│   │   ├── search_tools.py
│   │   ├── patch_tools.py
│   │   └── test_tools.py
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── schemas.py
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── state.py
│   │   ├── workflow.py
│   │   ├── nodes.py
│   │   ├── routing.py
│   │   └── prompts/
│   │       ├── planner.txt
│   │       ├── solver.txt
│   │       └── reviewer.txt
│   │
│   ├── sandbox/
│   │   ├── __init__.py
│   │   ├── executor.py
│   │   └── Dockerfile
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py
│   │   └── approval_service.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── repositories.py
│   │   ├── issues.py
│   │   ├── tasks.py
│   │   └── approvals.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── models.py
│   │   └── repository.py
│   │
│   └── tests/
│       ├── unit/
│       └── integration/
│
├── frontend/
├── evaluation/
├── workspace/
├── docs/
│   ├── architecture.md
│   └── setup.md
│
├── .venv/
├── .env
├── .env.example
├── .gitignore
├── AGENTS.md
├── requirements.txt
├── docker-compose.yml
└── README.md