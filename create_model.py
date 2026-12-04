"""Build a ZEN-garden dataset: python create_model.py [planning|calibration]

planning (default): 2030 and 2040 with all scenarios; calibration: 2023 only.
"""
import sys
from pathlib import Path

from zen_creator import Config, Model

from global_vars import case_from_argv

# Importing registers the custom elements with zen-creator for Model.from_config().
from zen_namibia.elements import (  # noqa: F401
    carriers,
    conversion_technologies,
    energy_systems,
    storage_technologies,
    transport_technologies,
)


def create_model(case: dict[str, Path]) -> Model:
    config_path = case["config"]
    config = Config.load_from_yaml(config_path)
    if config.source_path is not None:
        source_path = Path(config.source_path)
        if not source_path.is_absolute():
            config.source_path = str(config_path.parent.parent / source_path)

    model = Model.from_config(config)

    model.name = case["dataset"].name
    model.output_folder = case["dataset"].parent

    model.build()
    model.validate()
    model.write()

    # ZEN-garden expects these folders even without storage or transport technologies
    (model.output_path / "set_technologies" / "set_storage_technologies").mkdir(
        parents=True, exist_ok=True
    )
    (model.output_path / "set_technologies" / "set_transport_technologies").mkdir(
        parents=True, exist_ok=True
    )

    return model


if __name__ == "__main__":
    create_model(case_from_argv(sys.argv))
