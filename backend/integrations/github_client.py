import requests

from backend.config import GITHUB_API_URL, GITHUB_TOKEN

def github_request(endpoint: str, params= None):
    url = f"{GITHUB_API_URL}{endpoint}"

    headers = {
        "Accept": "application/vnd.github+json"
    }

    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    response = requests.get(
        url, 
        headers=headers, 
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()

def get_authenticated_user():
    return github_request("/user")

def get_repository(owner: str, repo: str) -> dict:
    return github_request(f"/repos/{owner}/{repo}")

def get_issue(owner: str, repo: str, issue_number: int) -> dict:
    if issue_number <= 0:
        raise ValueError("Issue number must be valid !!!")
    
    endpoint = f"/repos/{owner}/{repo}/issues/{issue_number}"

    issue = github_request(endpoint)

    if "pull_request" in issue:
        raise ValueError("The given Number belongs to pull request !!")

    return issue

def get_issues(owner: str, repo: str, state: str ="open", page: int = 1, per_page: int = 30) -> list[dict]:
    endpoint = f"/repos/{owner}/{repo}/issues"

    params = {
        "state" : state,
        "page": page,
        "per_page": per_page
    }

    issues = github_request(endpoint, params= params)

    return [
        issue for issue in issues
        if "pull_request" not in issue
    ]

def get_issue_comments(owner: str, repo: str, issue_number: int, page: int = 1, per_page: int = 30) -> list[dict]:

    #python concatinates these adjacent strings
    endpoint = (
        f"repos/{owner}/repo"
        f"/issues/{issue_number}/comments"
    )

    params = {
        "page": page,
        "per_page": per_page
    }

    return github_request(endpoint, params=params)

def get_issue_context(owner: str, repo: str, issue_number: int) -> dict:

    issue = get_issue(owner, repo, issue_number)

    comments = get_issue_comments(owner, repo, issue_number)

    issue_context = {
        "repository": f"{owner}/{repo}",
        "issue_number": issue["number"],
        "title": issue["titile"],
        "description": issue.get("body") or "",
        "state": issue["state"],
        "labels": [
            label["name"] for label in issue["labels"]
        ],
        "comments": [
            {
                "author": comment["user"]["login"],
                "body": comment["body"]
            }
            for comment in comments
        ]
    }

    return issue_context


