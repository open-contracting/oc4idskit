import pytest

from oc4idskit.__main__ import main
from oc4idskit.combine import combine_project_packages
from oc4idskit.exceptions import MissingProjectsWarning
from tests import assert_streaming


def test_command(capsys, monkeypatch):
    assert_streaming(
        capsys,
        monkeypatch,
        main,
        ["combine-project-packages"],
        ["project_package_split.json"],
        ["project_package_combined.json"],
    )


def test_command_warning(capsys, monkeypatch):
    def data():
        yield {}

    with pytest.warns(MissingProjectsWarning) as records:
        output = combine_project_packages(data())

    assert output == {"uri": "", "publisher": {}, "publishedDate": "", "version": "0.9", "projects": []}
    assert len(records) == 1
    assert str(records[0].message) == 'item 0 has no "projects" field (check that it is a project package)'


@pytest.mark.parametrize("published_date", ["", None])
def test_latest_published_date(published_date):
    # The middle package is the newest in UTC, despite its earlier local date.
    dates = ["2024-03-01T01:00:00+02:00", "2024-02-29T22:30:00-01:00", "2024-02-29T23:00:00Z"]
    packages = ({"publishedDate": value, "projects": [{"id": i}]} for i, value in enumerate(dates))

    output = combine_project_packages(packages, published_date=published_date)

    assert output["publishedDate"] == dates[1]
    assert output["projects"] == [{"id": 0}, {"id": 1}, {"id": 2}]


def test_explicit_package_metadata():
    packages = [{"publishedDate": "2024-03-01T00:00:00Z", "publisher": {"name": "Source"}, "projects": []}]
    output = combine_project_packages(packages, published_date="2024-02-01T00:00:00Z", publisher={"name": "Combined"})
    assert output["publishedDate"] == "2024-02-01T00:00:00Z"
    assert output["publisher"] == {"name": "Combined"}


def test_missing_and_invalid_published_dates():
    packages = [{"projects": []}] + [
        {"publishedDate": value, "projects": []} for value in (None, "", "unknown", "2024-03-01T00:00:00")
    ]
    assert combine_project_packages(packages)["publishedDate"] == ""
    packages.append({"publishedDate": "2024-02-01T00:00:00Z", "projects": []})
    assert combine_project_packages(packages)["publishedDate"] == "2024-02-01T00:00:00Z"
