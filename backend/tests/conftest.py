from pathlib import Path

import pytest

from tests.synthetic import write_dataset


@pytest.fixture(scope="session")
def trained(tmp_path_factory) -> dict[str, Path]:
    """Train both routes once on small synthetic data and return the paths involved."""
    from training.train import main

    root = tmp_path_factory.mktemp("ett")
    data, artefacts, samples = root / "data", root / "artefacts", root / "samples"
    write_dataset(data, n_trips=40, points_per_trip=15)
    main(["--data", str(data), "--out", str(artefacts), "--samples-out", str(samples), "--svr-train-size", "2000"])
    return {"data": data, "artefacts": artefacts, "samples": samples}
