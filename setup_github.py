import re
import shutil
import subprocess
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_ROOT / "config" / "github.yaml"
REMOTE_NAME = "github"


def run(*command, capture_output=False, check=True):
    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=capture_output,
        check=False,
    )
    if check and result.returncode:
        raise SystemExit(
            f"Command failed with exit code {result.returncode}: {' '.join(command)}"
        )
    return result


def load_config():
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict) or not isinstance(config.get("github"), dict):
        raise SystemExit(f"Missing or invalid 'github' settings in {CONFIG_PATH}")

    github = config["github"]
    username = github.get("username")
    repository = github.get("repository")
    visibility = github.get("visibility")
    branch = github.get("default_branch")

    if not all(isinstance(value, str) and value.strip() for value in (
        username, repository, visibility, branch
    )):
        raise SystemExit(
            "github.username, github.repository, github.visibility, and "
            "github.default_branch must be non-empty strings."
        )

    username = username.strip()
    repository = repository.strip().removesuffix(".git")
    visibility = visibility.strip().lower()
    branch = branch.strip()

    if not re.fullmatch(r"[A-Za-z0-9-]+", username):
        raise SystemExit("github.username must be a GitHub username, not a URL.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository):
        raise SystemExit("github.repository contains invalid characters.")
    if visibility not in {"public", "private"}:
        raise SystemExit("github.visibility must be 'public' or 'private'.")

    git_config = config.get("git", {})
    if not isinstance(git_config, dict):
        raise SystemExit("The 'git' settings must be a YAML mapping.")

    commit_message = git_config.get("commit_message", "Update project")
    if not isinstance(commit_message, str) or not commit_message.strip():
        raise SystemExit("git.commit_message must be a non-empty string.")

    auto_commit = git_config.get("auto_commit", True)
    if not isinstance(auto_commit, bool):
        raise SystemExit("git.auto_commit must be true or false.")

    project_config = config.get("project", {})
    if not isinstance(project_config, dict):
        raise SystemExit("The 'project' settings must be a YAML mapping.")
    description = project_config.get("description", "")
    if not isinstance(description, str):
        raise SystemExit("project.description must be a string.")

    return {
        "target": f"{username}/{repository}",
        "visibility": visibility,
        "branch": branch,
        "commit_message": commit_message.strip(),
        "auto_commit": auto_commit,
        "description": description.strip(),
    }


def main():
    settings = load_config()

    for executable in ("git", "gh"):
        if shutil.which(executable) is None:
            if executable == "gh":
                raise SystemExit(
                    "GitHub CLI (gh) was not found. Install it with "
                    "`winget install --id GitHub.cli`, open a new terminal, "
                    "then run `gh auth login`."
                )
            raise SystemExit("Git was not found. Install Git and reopen the terminal.")

    run("gh", "auth", "status")
    run("gh", "auth", "setup-git")
    run("git", "init")
    run("git", "branch", "-M", settings["branch"])

    remotes = run("git", "remote", capture_output=True).stdout.splitlines()
    remote_url = f"https://github.com/{settings['target']}.git"
    if REMOTE_NAME in remotes:
        current_url = run(
            "git", "remote", "get-url", REMOTE_NAME, capture_output=True
        ).stdout.strip()
        if current_url.rstrip("/").removesuffix(".git").casefold() != (
            remote_url.removesuffix(".git").casefold()
        ):
            raise SystemExit(
                f"Git remote '{REMOTE_NAME}' already points to {current_url}. "
                f"Change it to {remote_url} before continuing."
            )

    if settings["auto_commit"]:
        run("git", "add", "--all")
        staged = run("git", "diff", "--cached", "--quiet", check=False)
        if staged.returncode == 1:
            run("git", "commit", "-m", settings["commit_message"])
        elif staged.returncode != 0:
            raise SystemExit("Could not check for staged Git changes.")

    repo_check = run(
        "gh", "repo", "view", settings["target"], capture_output=True, check=False
    )
    if repo_check.returncode:
        command = [
            "gh",
            "repo",
            "create",
            settings["target"],
            f"--{settings['visibility']}",
        ]
        if settings["description"]:
            command.extend(["--description", settings["description"]])
        run(*command)
        print(f"Created GitHub repository {settings['target']}.")
    else:
        print(f"Using existing GitHub repository {settings['target']}.")

    if REMOTE_NAME not in remotes:
        run("git", "remote", "add", REMOTE_NAME, remote_url)

    run("git", "push", "--set-upstream", REMOTE_NAME, settings["branch"])
    print(f"Pushed branch '{settings['branch']}' to {settings['target']}.")


if __name__ == "__main__":
    main()
