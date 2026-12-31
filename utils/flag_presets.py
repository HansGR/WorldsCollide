"""Presets: one flag that stands for a whole flagset.

A mode flag (-brush) brings a table of default flags with it.  expand() adds
them to the command line before argparse sees it, so every flag group parses,
validates and logs them exactly as if they had been typed.  A default is left
out when the user

- gave that flag themselves (their value wins),
- gave another flag of the same mutually exclusive group, or
- removed it with `-no FLAG` (written without its dash: `-no dgne`).

The mutually exclusive groups and the option names are read from the parser,
so there is no second table to keep in step with the flag definitions.
"""

NO_FLAG = "-no"

def _option_actions(parser):
    return {option : action for action in parser._actions for option in action.option_strings}

def _exclusive_partners(parser):
    """action -> every action it cannot be given together with"""
    partners = {}
    for group in parser._mutually_exclusive_groups:
        for action in group._group_actions:
            partners.setdefault(action, set()).update(group._group_actions)
    return partners

def removed_flags(argv):
    """The flags named by `-no FLAG` in argv, with their dash."""
    removed = []
    for index, token in enumerate(argv[:-1]):
        if token == NO_FLAG:
            removed.append("-" + argv[index + 1].lstrip("-"))
    return removed

def expand(parser, argv, defaults):
    """argv with the preset's defaults appended.

    defaults: a list of token lists, the flag first: [["-stl", "15"], ["-nosaves"], ...]
    """
    option_actions = _option_actions(parser)
    partners = _exclusive_partners(parser)

    given = set()
    for token in argv:
        if token in option_actions:
            given.add(option_actions[token])
    blocked = set(given)
    for action in given:
        blocked.update(partners.get(action, ()))

    removed = {option_actions[flag] for flag in removed_flags(argv) if flag in option_actions}

    expanded = list(argv)
    for tokens in defaults:
        flag = tokens[0]
        if flag not in option_actions:
            raise ValueError(f"preset default {flag} is not a flag")
        action = option_actions[flag]
        if action in blocked or action in removed:
            continue
        expanded.extend(tokens)
        # one default also blocks later defaults of its own exclusive group
        blocked.add(action)
        blocked.update(partners.get(action, ()))
    return expanded
