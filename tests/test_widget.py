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
