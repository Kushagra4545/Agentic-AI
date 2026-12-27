import json 

from backend.tools.file_tools import (
    get_file_tree,
    search_code,
    read_file
)

from backend.agents.state import AgentState

from backend.tools.file_tools import (
    replace_text,
    write_file
)

from backend.tools.test_tools import run_tests

from backend.integrations.git_client import (
    get_git_diff,
    run_git_command
)

from backend.agents.recovery import (
    get_diff_fingerprint
)

def create_tool_schema(name, description, properties):

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties.keys()),
                "additionalProperties": False
            }
        }
    }

TOOLS = [
    create_tool_schema(
        name="get_file_tree",
        description="Get the repository file structure.",
        properties={}
    ),

    create_tool_schema(
        name="search_code",
        description="Search repository files for a keyword.",
        properties={
            "query": {
                "type": "string",
                "description": "Keyword to search for"
            }
        }
    ),

    create_tool_schema(
        name= "read_file",
        description="Read a specific range of lines from a file.",
        properties={
            "file_path": {
                "type": "string",
                "description": "Repository-realtive file path"
            },
            "start_line": {
                "type" : "integer",
                "description": "Starting line number" 
            },
            "end_line": {
                "type" : "integer",
                "description" : "Ending line number"
            }
        }
    )
]

REPAIR_TOOLS = TOOLS + [

    create_tool_schema(
        name = "replace_text",
        description= "Replace a unique block of existing code.",
        properties= {
            "file_path": {
                "type": "string"
            },
            "old_text": {
                "type": "string"
            },
            "new_text": {
                "type": "string"
            }
        }
    ),

    create_tool_schema(
        name = "run_tests",
        description = "Run repository tests inside the Docker sandbox.",
        properties= {}
    ),

    create_tool_schema(
        name = "get_git_diff",
        description= "Show the current repository modifications.",
        properties = {}
    )
]

def execute_tool(name: str, arguments: str, repo_path):

    try:

        args = json.loads(arguments)

        if not isinstance(args, dict):
            raise ValueError("Arguments must be an object")

        if name == "get_file_tree":

            if args:
                raise ValueError("Unexpected arguments")

            result = get_file_tree(repo_path, max_files=200)

        elif name == "search_code":

            if set(args) != {"query"}:
                raise ValueError("Invalid search arguments")

            if not isinstance(args["query"], str):
                raise ValueError("Query must be a string")

            result = search_code(
                repo_path,
                args["query"],
                max_results=20
            )

        elif name == "read_file":

            if set(args) != {
                "file_path", "start_line", "end_line"
            }:
                raise ValueError("Invalid read arguments")

            start = args["start_line"]
            end = args["end_line"]

            if (
                not isinstance(args["file_path"], str)
                or type(start) is not int
                or type(end) is not int 
                or start < 1
                or end < start
                or end - start + 1 > 120
            ):
                raise ValueError("Invalid file path or line range")

            result = read_file(
                repo_path,
                args["file_path"],
                start,
                end
            )

        else:
            raise ValueError("Unknown tool")

        return {
            "success": True,
            "result": result
        }

    except (ValueError, OSError, RuntimeError) as error:

        return {
            "success": False,
            "error": str(error)
        }


def get_verified_diff(state: AgentState) -> str:

    output = run_git_command(
        ["diff", "--name-only", "--no-renames", "-z", "HEAD", "--"],
        cwd = state.repo_path
    )

    changed_files = set(
        file for file in output.split("\0") if file
    )

    untracked = run_git_command(
        ["ls-files", "--others", "--exclude-standard", "-z"],
        cwd = state.repo_path
    )

    if untracked:
        raise ValueError("Unexpected untracked files found")

    if not changed_files.issubset(state.editable_files):
        raise ValueError("Changes detected outside approved files")

    state.modified_files = sorted(changed_files)

    return get_git_diff(state.repo_path)

def execute_repair_tools(name: str, arguments: str, state: AgentState):
    try:

        if name in {
            "get_file_tree",
            "search_code",
            "read_file"
        }:
            return execute_tool(
                name, 
                arguments,
                state.repo_path
            )

        args = json.loads(arguments)

        if not isinstance(args, dict):
            raise ValueError("Invalid arguments")

        if name in {"replace_text", "write_file"}:

            required = (
                {"file_path", "old_text", "new_text"}
                if name == "replace_text"
                else {"files_path", "content"}
            )

            if set(args) != required:
                raise ValueError("Invalid argumenmts")

            if not all(isinstance(v, str) for v in args.values()):
                raise ValueError("Arguments must be in strings")

            if args["file_path"] not in state.editable_files:
                raise ValueError("File is not approved for editing")

            if state.edit_attempts >= 5:
                raise ValueError("edit limit reached")

            state.invalidate_tests()
            state.edit_attempts += 1

            if name == "replace_text":
                replace_text(
                    state.repo_path,
                    args["file_path"],
                    args["old_text"],
                    args["new_text"]
                )

            else:

                write_file(
                    state.repo_path,
                    args["file_path"],
                    args["content"]
                )

            return {
                "success": True,
                "message": "File updated. Run tests again."
            }

        elif name == "run_tests":

            if args:
                raise ValueError("Unexpected arguments")

            if state.test_runs >= 5:
                raise ValueError("Test execution limit reached")

            state.invalidate_tests()

            before = get_verified_diff(state)

            state.test_runs += 1

            result = run_tests(state.repo_path)

            after = get_verified_diff(state)

            if before != after:
                raise ValueError("Repository changed during testing")

            state.latest_test_result = result

            if result["status"] == "passed":
                state.tested_diff = after

            return {
                "success": True,
                "result": result
            }

        elif name == "get_git_diff":

            if args:
                raise ValueError("Unexpected arguments")

            return {
                "success": True,
                "result": get_verified_diff(state)
            }

        else:

            raise ValueError("Unknown tool")

    except (ValueError, OSError, RuntimeError) as error:

        return {
            "success": False,
            "error": str(error)
        }

