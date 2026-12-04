# pyhearts

pyhearts is a command-line implementation of [Black Lady](https://en.wikipedia.org/wiki/Black_Lady), a variant of the [Hearts card game](<https://en.wikipedia.org/wiki/Hearts_(card_game)>). It is written in Python.

[Watch a (silent) interactive demo here](https://asciinema.org/a/8AABj57tNrWet6oP)

## Installation

### Try it out with GitHub Codespaces

Press this magic button to automatically install and run the program in GitHub Codespaces:

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/aaeast/pyhearts)

### Locally with `pipx`

[Install pipx](https://pipx.pypa.io/stable/how-to/install-pipx.html), then run the following in the command line:

```bash
pipx install "git+https://github.com/aaeast/pyhearts"

pyhearts
```

### Locally with `pip`

Run the following in the command line:

```bash
pip install "git+https://github.com/aaeast/pyhearts"
```

## Citations

This project uses the following libraries:

| Library                                                | License Type | Usage                                          |
| :----------------------------------------------------- | :----------- | :--------------------------------------------- |
| [pydealer](https://pydealer.readthedocs.io/en/latest/) | GNU GPLv3    | classes for simulating a deck of playing cards |

## Tutorials, Documentation, Code Referenced, and Tooling

- [RealPython: Implementing Interfaces in Python: ABCs and Protocols](https://realpython.com/python-interface/). Taught me how to make an abstract base class for players, which was useful for creating a consistent interface.
- [Ruff](https://docs.astral.sh/ruff) and [ty](https://docs.astral.sh/ty/): Automated linting and type-checking, respectively, helping to find problems before they could happen!
- [pytest](https://docs.pytest.org/en/stable/): Unit test framework, helping to ensure that when something broke after a code change, I knew about it.
