"""Weft: living interlinear editions."""
import yaml

__version__ = "0.1.0"

# The library is over a hundred megabytes of YAML. libyaml's reader gives the same data as PyYAML's own, several
# times as fast; yaml.safe_load looks the name up when it is called, so this one line serves every caller.
if yaml.__with_libyaml__:
    yaml.SafeLoader = yaml.CSafeLoader
