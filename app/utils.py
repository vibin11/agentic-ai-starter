def mask_secret(value: str, prefix: int = 7, suffix: int = 4) -> str:
    if not value:
        return ""

    if len(value) <= prefix + suffix:
        return "*" * len(value)

    return f"{value[:prefix]}{'*' * (len(value) - prefix - suffix)}{value[-suffix:]}"
