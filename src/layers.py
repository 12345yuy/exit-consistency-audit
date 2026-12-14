import typing

def _unknown() -> dict:
    return {"layer": "", "status": "unknown", "detail": "insufficient data"}

def check_timezone(
    declared_offset_min: typing.Optional[int],
    exit_offset_min: typing.Optional[int],
    tolerance_min: int = 60,
) -> dict:
    if declared_offset_min is None or exit_offset_min is None:
        return {"layer": "timezone", "status": "unknown", "detail": "missing offset"}
    diff = abs(declared_offset_min - exit_offset_min)
    if diff <= tolerance_min:
        return {"layer": "timezone", "status": "consistent", "detail": f"diff {diff} within {tolerance_min}"}
    return {"layer": "timezone", "status": "inconsistent", "detail": f"diff {diff} exceeds {tolerance_min}"}


def check_locale(
    declared_language: typing.Optional[str],
    exit_region: typing.Optional[str],
    region_languages: typing.Optional[dict],
) -> dict:
    if not declared_language or not exit_region or not region_languages:
        return {"layer": "locale", "status": "unknown", "detail": "missing data"}
    prefix = declared_language.split("-")[0]
    if exit_region not in region_languages:
        return {"layer": "locale", "status": "unknown", "detail": "region not in map"}
    langs = region_languages.get(exit_region, [])
    if prefix in [l.split("-")[0] for l in langs]:
        return {"layer": "locale", "status": "consistent", "detail": f"{prefix} valid for {exit_region}"}
    return {"layer": "locale", "status": "inconsistent", "detail": f"{prefix} not valid for {exit_region}"}


def check_webrtc(
    observed_addresses: typing.Optional[typing.List[str]],
    exit_address: typing.Optional[str],
) -> dict:
    if observed_addresses is None or exit_address is None:
        return {"layer": "webrtc", "status": "unknown", "detail": "missing data"}
    filtered = [
        a for a in observed_addresses
        if a and not a.endswith(".local")
    ]
    if not filtered:
        return {"layer": "webrtc", "status": "unknown", "detail": "no addresses observed"}
    for addr in filtered:
        if addr != exit_address:
            return {"layer": "webrtc", "status": "inconsistent", "detail": f"{addr} differs from exit"}
    return {"layer": "webrtc", "status": "consistent", "detail": "all addresses match exit"}


def check_dns(
    resolver_region: typing.Optional[str],
    exit_region: typing.Optional[str],
    resolver_is_local: typing.Optional[bool],
) -> dict:
    if resolver_region is None or exit_region is None or resolver_is_local is None:
        return {"layer": "dns", "status": "unknown", "detail": "missing data"}
    if resolver_is_local and resolver_region != exit_region:
        return {"layer": "dns", "status": "inconsistent", "detail": "local resolver in different region"}
    return {"layer": "dns", "status": "consistent", "detail": "resolver locality matches exit"}


def check_version(
    claimed_major: typing.Optional[int],
    observed_major: typing.Optional[int],
) -> dict:
    if claimed_major is None or observed_major is None:
        return {"layer": "version", "status": "unknown", "detail": "missing data"}
    if claimed_major == observed_major:
        return {"layer": "version", "status": "consistent", "detail": "major versions match"}
    return {"layer": "version", "status": "inconsistent", "detail": "major versions differ"}
