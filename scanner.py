# Minimal helper for mapping neglect days -> state label
def assign_state(neglect_days: int, ranges: dict) -> str:
    """
    ranges example: {"green":[0,3], "amber":[4,14], "red":[15,9999]}
    Returns one of: "green", "amber", "red"
    """
    for state, (lo, hi) in ranges.items():
        if lo <= neglect_days <= hi:
            return state
    return "red"  # default to red if out of range
