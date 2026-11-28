from typing import Dict, Any, Optional
from langchain_core.tools import tool
from github import Github
from app.config import settings

@tool
def create_github_pull_request(
    branch_name: str,
    title: str,
    body: str,
    base_branch: str = "main",
    repo_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Creates a pull request on the target GitHub repository for reviewed agent changes.
    """
    target_repo = repo_name or f"{settings.GITHUB_ORG_OR_USER}/{settings.DEFAULT_REPO_NAME}"
    
    if not settings.GITHUB_ACCESS_TOKEN:
        # Mock mode for testing without token
        return {
            "status": "mock_success",
            "pr_url": f"https://github.com/{target_repo}/pull/1",
            "branch": branch_name,
            "title": title
        }

    try:
        gh = Github(settings.GITHUB_ACCESS_TOKEN)
        repo = gh.get_repo(target_repo)
        pr = repo.create_pull(
            title=title,
            body=body,
            head=branch_name,
            base=base_branch
        )
        return {
            "status": "success",
            "pr_number": pr.number,
            "pr_url": pr.html_url,
            "branch": branch_name
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
