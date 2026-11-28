import sys
from pathlib import Path
from functools import lru_cache

@lru_cache(maxsize=1) # Cachefirstsearchresults, andsubsequentcalls will notrepeatover theparentdirectory toimproveperformance.
def get_project_root(
    start: Path | None = None,
    markers: tuple[str, ...] = (".git", "main.py", "requirements.txt")
) -> Path:
    """Automaticallysearch for therootdirectory."""
    if start is None:

        start = Path(__file__).resolve()
    elif not isinstance(start, Path):
        start = Path(start).resolve()


    for parent in [start, *start.parents]:
        if any((parent / marker).exists() for marker in markers):
            return parent


    return start.parent


def add_project_root_to_sys_path() -> Path:
    """Add therootdirectory to sys.path."""
    root = get_project_root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))  # Insert to sys.path Firstprioritysearch
    return root



if __name__ == "__main__":
    root = add_project_root_to_sys_path()
    print(f"ProjectRootDirectory: {root}")
    print("sys.path Thefirstfew", sys.path[:3])
