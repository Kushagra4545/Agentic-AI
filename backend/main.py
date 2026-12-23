import json

from backend.integrations.github_client import (
    get_all_issues,
    session
)

def main():
    owner = input("Repository owner: ").strip()
    repo = input("Repository Name").strip()

    issues = get_all_issues(owner, repo)

    print("Total Issues: ", len(issues))

    for issue in issues:
        print(issue["number"], issue["title"])

if __name__ == "__main__":
    try:
        main()
    finally:
        session.close()
