import os


def res_path(path: str) -> str:
	return os.path.join(os.path.dirname(__file__), path)
