"""External output paths; never mutate a verified source snapshot."""
from pathlib import Path

def external_new_path(path, protected):
    path=Path(path).resolve()
    protected=Path(protected).resolve()
    if path == protected or protected in path.parents:
        raise ValueError('Output must be outside the application/source directory')
    if path.exists(): raise FileExistsError(f'Output already exists: {path}')
    return path

def new_output_dir(path, protected):
    path=external_new_path(path,protected)
    path.mkdir(parents=True,exist_ok=False)
    return path
