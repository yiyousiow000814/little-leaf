"""Evidence-backed report with fail-closed mandatory asset/rule coverage."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from collections.abc import Mapping
from enum import Enum

from .rules import RULES
from .scenarios import FAULTS, SCENARIOS


class Status(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"
    NOT_APPLICABLE = "NOT APPLICABLE"


@dataclass(frozen=True)
class RuleResult:
    asset_id: str
    part: str
    rule: str
    status: Status
    measured: object
    expected: object
    revision: str
    evidence: str
    reason: str = ""
    scope: str = "mandatory"
    case: str = ""
    qualification_ref: str = ""

    def validate(self, revision, assets):
        if self.asset_id not in assets or self.rule not in RULES:
            raise ValueError(f"Unregistered asset or rule: {self.asset_id} / {self.rule}")
        if self.revision != revision:
            raise ValueError(f"Evidence revision mismatch for {self.asset_id} / {self.rule}")
        if not isinstance(self.status, Status) or not self.part or not self.evidence.strip():
            raise ValueError("A status, part and evidence are required")
        if self.scope not in {"mandatory", "declaration", "runtime-probe"}:
            raise ValueError(f"Unknown evidence scope: {self.scope}")
        if self.status in {Status.PASS, Status.FAIL} and (
            self.measured is None or self.expected is None
        ):
            raise ValueError("PASS and FAIL require measured and expected values")
        if self.status in {Status.UNKNOWN, Status.NOT_APPLICABLE} and not self.reason.strip():
            raise ValueError(f"{self.status.value} requires a reason")


@dataclass(frozen=True)
class CaseRequirement:
    id: str
    acceptance_ref: str


@dataclass(frozen=True)
class Exemption:
    reason: str
    acceptance_ref: str


@dataclass(frozen=True)
class CoverageContract:
    required_cases: Mapping[tuple[str, str], tuple[CaseRequirement, ...]] = field(default_factory=dict)
    exemptions: Mapping[tuple[str, str], Exemption] = field(default_factory=dict)

    def validate(self, assets):
        if self.required_cases.keys() & self.exemptions.keys():
            raise ValueError("An asset/rule cannot require cases and be exempt")
        for asset_id, rule in self.required_cases.keys() | self.exemptions.keys():
            if asset_id not in assets or rule not in RULES:
                raise ValueError(f"Invalid coverage key: {asset_id} / {rule}")
        for key, cases in self.required_cases.items():
            if not cases or any(not case.id.strip() or not case.acceptance_ref.strip() for case in cases):
                raise ValueError(f"{key}: required cases and their acceptance references must be defined")
            if len({case.id for case in cases}) != len(cases):
                raise ValueError(f"{key}: repeated required case")
        for key, exemption in self.exemptions.items():
            if not exemption.reason.strip() or not exemption.acceptance_ref.strip():
                raise ValueError(f"{key}: exemption requires a reason and an acceptance reference")


def _combine(rows, cases, exemption, registered):
    if any(row.status == Status.FAIL for row in rows):
        return Status.FAIL
    if not registered:
        return Status.UNKNOWN
    for requirement in cases:
        matching = [row for row in rows if (
            row.scope == "mandatory"
            and row.case == requirement.id
            and row.qualification_ref == requirement.acceptance_ref
        )]
        if not matching or any(row.status != Status.PASS for row in matching):
            return Status.UNKNOWN
    if cases:
        return Status.PASS
    if exemption and not any(row.status == Status.UNKNOWN for row in rows):
        return Status.NOT_APPLICABLE
    return Status.UNKNOWN


def build_report(revision, assets, results, inventory_issues=(), *, contract=None):
    assets = tuple(assets)
    sources = {asset.id: asset for asset in assets}
    if len(sources) != len(assets):
        raise ValueError("Asset IDs must be unique")
    contract = contract if contract is not None else CoverageContract()
    contract.validate(sources)
    by_key = defaultdict(list)
    for row in results:
        row.validate(revision, sources)
        by_key[row.asset_id, row.rule].append(row)

    inventory_issues = list(inventory_issues)
    matrix = []
    counts = Counter()
    rule_counts = {rule: Counter() for rule in RULES}
    for asset_id, asset in sorted(sources.items()):
        for rule, requirement in RULES.items():
            key = (asset_id, rule)
            rows = by_key[key]
            cases = contract.required_cases.get(key, ())
            exemption = contract.exemptions.get(key)
            status = _combine(rows, cases, exemption, asset.registered)
            if status == Status.NOT_APPLICABLE:
                rows.append(RuleResult(
                    asset_id, "applicability", rule, status, None, requirement, revision,
                    exemption.acceptance_ref, exemption.reason,
                    qualification_ref=exemption.acceptance_ref,
                ))
            counts[status.value] += 1
            rule_counts[rule][status] += 1
            if status == Status.UNKNOWN and not any(
                row.status == Status.UNKNOWN and row.scope == "mandatory" for row in rows
            ):
                rows.append(RuleResult(
                    asset_id, "unresolved", rule, Status.UNKNOWN, None, requirement,
                    revision, asset.source, "Mandatory observation or applicability review is missing.",
                ))
            matrix.append({
                "asset_id": asset_id,
                "rule": rule,
                "status": status.value,
                "required_cases": [asdict(case) for case in cases],
                "evidence": [asdict(row) for row in rows],
            })
    return {
        "revision": revision,
        "inventory": [asset.record() for _, asset in sorted(sources.items())],
        "inventory_issues": inventory_issues,
        "registered": sum(asset.registered for asset in assets),
        "denominator": len(matrix),
        "counts": {status.value: counts[status.value] for status in Status},
        "matrix": matrix,
        "rule_coverage": {
            rule: {status.value: totals[status] for status in Status}
            for rule, totals in rule_counts.items()
        },
        "qualified_rule_ids": [
            rule for rule, totals in rule_counts.items()
            if not inventory_issues and totals[Status.PASS] > 0
            and totals[Status.UNKNOWN] == 0 and totals[Status.FAIL] == 0
        ],
        "scenario_coverage": {
            scenario: {check: Status.UNKNOWN.value for check in checks}
            for scenario, checks in SCENARIOS.items()
        },
        "production_mutations": dict.fromkeys(FAULTS, Status.UNKNOWN.value),
    }
