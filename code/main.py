"""Convert SNIRF files to BIDS directories."""

from pathlib import Path
from tomllib import load
from mne.io import read_raw_snirf
from mne_bids import (
    BIDSPath,
    make_dataset_description,
    write_raw_bids,
    anonymize_dataset,
)


def convert(file: Path, subject: str = None):
    raw = read_raw_snirf(file, optode_frame="mni", preload=False)
    raw.info["line_freq"] = 50

    if subject is None:
        subject = raw.info.get("Participant")

    bids_path = BIDSPath(
        subject=subject,
        check=True,
        task=params["tool"]["project"]["task"],
        root=Path(),
    )

    write_raw_bids(raw=raw, bids_path=bids_path, overwrite=True)


def make_description(params: dict, path: Path) -> None:
    authors = None
    if params["project"]["authors"]:
        authors = [a["name"] for a in params["project"]["authors"]]

    make_dataset_description(
        name=params["project"]["name"],
        path=path,
        authors=authors,
        dataset_type="raw",
        overwrite=True,
    )


if __name__ == "__main__":
    with open(Path("pyproject.toml"), "rb") as f:
        params = load(f)

    files = Path("sourcedata").glob("**/*.snirf")
    if len(list(files)):
        for i, file in enumerate(files):
            convert(file, subject=f"{i + 1:03d}")

        make_description(params, path=Path())
    else:
        print("No files detected")
