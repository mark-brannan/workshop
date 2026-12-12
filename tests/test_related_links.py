"""Related: lines hold only links and code words; links resolve in every checkout here, code words in the map."""

import pytest

from shop import related


def test_every_link_resolves_where_its_repo_is_checked_out():
    dead, have = [], {}
    for md, repo, path in related.links():
        if repo not in have:
            have[repo] = (lambda c: related.tracked_paths(c) if c else None)(related.checkout(repo))
        if have[repo] is not None and path not in have[repo]:
            dead.append(f"{md.relative_to(related.build.ROOT)}: {repo}/{path}")
    assert not dead, "paths gone from their repo's main (fetch the checkout, then fix the link):\n" + "\n".join(dead)


def test_every_entry_is_a_link_or_a_code_word():
    bad = [(slug, e) for slug, _, rest in related.index() for e in rest if not related.WORD.match(e)]
    assert not bad, f"Related: entries neither a link nor a code word (a project with none has no line): {bad}"


def test_every_code_word_is_in_the_private_map():
    words = related.code_words()
    if words is None:
        pytest.skip("no private code-word map here")
    unknown = [(slug, e) for slug, _, rest in related.index() for e in rest if e not in words]
    assert not unknown, f"code words missing from the map: {unknown}"
