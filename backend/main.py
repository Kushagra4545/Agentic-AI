from backend.integrations.github_client import (
    get_authenticated_user,
    get_repository
)

def main():
    user = get_authenticated_user()

    print("Username:", user["login"])

    repo = get_repository("psf", "requests")

    print("Repository : ", repo["full_name"])
    print("Language : ", repo["language"])
    print("Default branch : ", repo["default_branch"])
    print("Clone Url : ", repo["clone_url"])

if __name__ == "__main__":
    main()
