import pytest

from shop.widget import github_repo, jsdelivr_url, widget_html


@pytest.mark.parametrize("remote", ["git@github.com:mark-brannan/workshop.git",
                                    "https://github.com/mark-brannan/workshop.git",
                                    "https://github.com/mark-brannan/workshop"])
def test_github_repo_from_ssh_and_https_remotes(remote):
    assert github_repo(remote) == "mark-brannan/workshop"


def test_non_github_remote_is_refused():
    with pytest.raises(ValueError):
        github_repo("git@gitlab.com:a/b.git")


def test_widget_loads_the_stl_pinned_to_the_commit():
    sha = "97e4774b99966eff1b1b0cdf69b1581016246934"
    url = jsdelivr_url("o/r", sha, "projects/p/out/p.stl")
    html = widget_html(url, "p", sha)
    assert f"'https://cdn.jsdelivr.net/gh/o/r@{sha}/projects/p/out/p.stl'" in html
    assert "__" not in html


def test_view_data_is_what_the_page_draws(tmp_path):
    import trimesh

    from shop.viewer import Body, write_viewer
    from shop.widget import view_data

    page = write_viewer(tmp_path / "v.html", "t", [Body("box", trimesh.creation.box((1, 2, 3)), "#123456")],
                        note="as installed", views={"close": ((0, 0, 0), (5, 5, 5))})
    d = view_data(page.read_text())
    (S,) = d["scenes"]
    assert [b["name"] for b in S["bodies"]] == ["box"] and S["note"] == "as installed"
    assert S["views"]["close"] == [[0, 0, 0], [5, 5, 5]]


def test_views_branch_is_one_flat_name_per_session_branch():
    from shop.widget import views_branch

    assert views_branch("claude/inline-3d-model-render-e0c4db") == "views/inline-3d-model-render-e0c4db"
    assert views_branch("feat/a/b") == "views/feat-a-b"
