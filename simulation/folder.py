"""Deletes the simulation's data folder, and nothing else."""
import shutil

from simulation.settings import PROJECT_ROOT

DATA_ROOT = (PROJECT_ROOT / "src" / "lingua" / "data").resolve()
OUTSIDE_MSG = "Refusing to delete {folder}: only a folder named '*sim' inside {root} is deleted."


def checked_folder(relative):
    """The absolute folder, only if its name ends in sim and it lies inside src/lingua/data."""
    folder = (PROJECT_ROOT / relative).resolve()
    if DATA_ROOT not in folder.parents or not folder.name.endswith("sim"):
        raise SystemExit(OUTSIDE_MSG.format(folder=folder, root=DATA_ROOT))
    return folder


def remove_data_folder(relative):
    shutil.rmtree(checked_folder(relative), ignore_errors=True)
