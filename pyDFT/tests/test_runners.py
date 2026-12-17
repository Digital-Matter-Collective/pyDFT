from pathlib import Path

import pytest

from .. import runners
from ..exceptions import ConfigurationError
from ..results import Result


def test_run_all_returns_single_result(monkeypatch: pytest.MonkeyPatch) -> None:
    config: dict[str, object] = {}
    expected = Result(num=1, num_iter=1)

    monkeypatch.setattr(runners, "read_config", lambda _: config)
    monkeypatch.setattr(runners, "run_exp", lambda _: expected)

    def unexpected_pool_call(*args: object) -> list[Result]:
        raise AssertionError("Multiprocessing must not run for a single config")

    monkeypatch.setattr(runners, "custom_imap_unordered", unexpected_pool_call)

    assert runners.run_all("config.json") is expected
    assert config["results"] == {
        "save_data": True,
        "save_images": True,
        "show_images": False,
        "save_report": True,
        "path_to_save": "result",
    }


def test_run_all_returns_multiprocessing_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config: dict[str, object] = {"results": {}, "multiprocessing": {}}
    config_pool: list[dict[str, object]] = [{"results": {}}]
    expected = [Result(num=1, num_iter=1)]

    monkeypatch.setattr(runners, "read_config", lambda _: config)
    monkeypatch.setattr(
        runners,
        "make_pool_parameters",
        lambda multiproc_config, base_config: (config_pool, len(config_pool)),
    )
    monkeypatch.setattr(
        runners,
        "custom_imap_unordered",
        lambda func, args, n_processes: expected,
    )

    assert runners.run_all("config.json") is expected


def test_make_pool_parameters_preserves_density_object() -> None:
    base_config = {
        "fluid": {
            "density": {
                "unit": "dimensionless",
                "value": 0.1,
            }
        },
        "results": {"path_to_save": "results"},
    }
    multiproc_config = {
        "run_parameters": [
            {
                "name_of_variable_parameter": "density",
                "subclass_of_variable_parameter": "fluid",
                "min_value": 0.1,
                "max_value": 0.3,
                "type_of_spacing": "lin",
                "num_bins": 2,
            }
        ]
    }

    config_pool, number_of_calculations = runners.make_pool_parameters(
        multiproc_config,
        base_config,
    )

    density_values = [
        config["fluid"]["density"]["value"] for config in config_pool
    ]
    assert number_of_calculations == 3
    assert density_values == pytest.approx([0.1, 0.2, 0.3])
    assert all(
        config["fluid"]["density"]["unit"] == "dimensionless"
        for config in config_pool
    )


def test_make_pool_parameters_rejects_unknown_parameter() -> None:
    base_config = {
        "fluid": {"T": 77.4},
        "results": {"path_to_save": "results"},
    }
    multiproc_config = {
        "run_parameters": [
            {
                "name_of_variable_parameter": "missing",
                "subclass_of_variable_parameter": "fluid",
                "min_value": 1.0,
                "max_value": 2.0,
                "type_of_spacing": "lin",
                "num_bins": 1,
            }
        ]
    }

    with pytest.raises(
        ConfigurationError,
        match=r"Unknown variable parameter 'fluid\.missing'",
    ):
        runners.make_pool_parameters(multiproc_config, base_config)


def test_process_count_is_positive_and_does_not_exceed_tasks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runners, "cpu_count", lambda: 2)
    assert runners._resolve_process_count(5, None) == 1

    monkeypatch.setattr(runners, "cpu_count", lambda: 64)
    assert runners._resolve_process_count(3, None) == 3
    assert runners._resolve_process_count(3, 10) == 3


def test_make_pool_dir_reads_only_sorted_json_files(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for filename in ("b.json", "a.JSON", "ignored.txt"):
        (tmp_path / filename).write_text("{}", encoding="utf-8")
    (tmp_path / "directory.json").mkdir()

    read_filenames: list[str] = []

    def fake_read_config(config_path: str) -> dict:
        read_filenames.append(Path(config_path).name)
        return {"results": {"path_to_save": "child-results"}}

    monkeypatch.setattr(runners, "read_config", fake_read_config)
    base_config = {"results": {"path_to_save": "results"}}

    config_pool, number_of_calculations = runners.make_pool_dir(
        {"configs_directory": str(tmp_path)},
        base_config,
    )

    assert read_filenames == ["a.JSON", "b.json"]
    assert number_of_calculations == 2
    assert [
        Path(config["results"]["path_to_save"]) for config in config_pool
    ] == [
        Path("results/multirun_dir_results/a"),
        Path("results/multirun_dir_results/b"),
    ]


def test_make_pool_dir_copies_base_results_for_each_config(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for filename in ("a.json", "b.json"):
        (tmp_path / filename).write_text("{}", encoding="utf-8")

    monkeypatch.setattr(runners, "read_config", lambda _: {})
    base_results = {
        "path_to_save": "results",
        "show_images": False,
    }
    base_config = {"results": base_results}

    config_pool, _ = runners.make_pool_dir(
        {"configs_directory": str(tmp_path)},
        base_config,
    )

    first_results = config_pool[0]["results"]
    second_results = config_pool[1]["results"]
    assert first_results is not second_results
    assert first_results is not base_results
    assert second_results is not base_results
    assert Path(first_results["path_to_save"]) == Path(
        "results/multirun_dir_results/a"
    )
    assert Path(second_results["path_to_save"]) == Path(
        "results/multirun_dir_results/b"
    )
    assert base_results["path_to_save"] == "results"
