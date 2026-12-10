"""Compatibility and directed migrations for local project JSON documents."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Mapping
from copy import deepcopy
from enum import StrEnum
from types import MappingProxyType

CURRENT_PROJECT_JSON_SCHEMA_VERSION = "1.7"
SUPPORTED_PROJECT_JSON_SCHEMA_VERSIONS = frozenset(
    {
        "1.0",
        "1.1",
        "1.2",
        "1.3",
        "1.4",
        "1.5",
        "1.6",
        CURRENT_PROJECT_JSON_SCHEMA_VERSION,
    }
)
MAX_PROJECT_JSON_MIGRATION_STEPS = 16

JsonDocument = dict[str, object]
JsonMigration = Callable[[JsonDocument], JsonDocument]
MigrationKey = tuple[str, str]


class JsonCompatibilityReason(StrEnum):
    """Machine-readable reason for a JSON compatibility failure."""

    ROOT_NOT_OBJECT = "root_not_object"
    MISSING_SCHEMA_VERSION = "missing_schema_version"
    INVALID_SCHEMA_VERSION_TYPE = "invalid_schema_version_type"
    UNSUPPORTED_SCHEMA_VERSION = "unsupported_schema_version"
    MIGRATION_CYCLE = "migration_cycle"
    MIGRATION_STEP_LIMIT = "migration_step_limit"
    INVALID_MIGRATION_RESULT = "invalid_migration_result"


class JsonCompatibilityError(ValueError):
    """Controlled failure while detecting or migrating a JSON document."""

    def __init__(
        self,
        reason: JsonCompatibilityReason,
        message: str,
        *,
        source_version: str | None = None,
        target_version: str | None = None,
    ) -> None:
        super().__init__(message)
        self.reason = reason
        self.source_version = source_version
        self.target_version = target_version


def _migrate_project_json_1_0_to_1_1(
    document: JsonDocument,
) -> JsonDocument:
    """Bump only the persistence schema version without inventing input data."""

    migrated = deepcopy(document)
    migrated["schema_version"] = "1.1"
    return migrated


def _migrate_project_json_1_1_to_1_2(
    document: JsonDocument,
) -> JsonDocument:
    """Bump only the persistence schema version without inventing a plan."""

    migrated = deepcopy(document)
    migrated["schema_version"] = "1.2"
    return migrated


def _migrate_project_json_1_2_to_1_3(
    document: JsonDocument,
) -> JsonDocument:
    """Bump the version without changing any previously stored input."""

    migrated = deepcopy(document)
    migrated["schema_version"] = "1.3"
    return migrated


def _migrate_project_json_1_3_to_1_4(document: JsonDocument) -> JsonDocument:
    """Preserve inputs without inventing physical totals or analogy evidence."""
    migrated = deepcopy(document)
    project = migrated.get("project")
    if isinstance(project, dict):
        environments = project.get("ambientes")
        if isinstance(environments, list):
            for environment in environments:
                if isinstance(environment, dict):
                    environment.setdefault("quantidade_pontos_tug_prevista", None)
                    environment.setdefault("justificativa_analogia", None)
    migrated["schema_version"] = "1.4"
    return migrated


def _migrate_project_json_1_4_to_1_5(document: JsonDocument) -> JsonDocument:
    """Preserve project input without assuming any measured circuit length."""
    migrated = deepcopy(document)
    migrated["schema_version"] = "1.5"
    return migrated


def _migrate_project_json_1_5_to_1_6(document: JsonDocument) -> JsonDocument:
    """Preserve inputs without inventing cable parameters or electrical criteria."""
    migrated = deepcopy(document)
    migrated["schema_version"] = "1.6"
    return migrated


def _migrate_project_json_1_6_to_1_7(document: JsonDocument) -> JsonDocument:
    """Preserve inputs without inventing upstream declarations."""
    migrated = deepcopy(document)
    migrated["schema_version"] = "1.7"
    return migrated


PROJECT_JSON_MIGRATIONS: Mapping[MigrationKey, JsonMigration] = MappingProxyType(
    {
        ("1.0", "1.1"): _migrate_project_json_1_0_to_1_1,
        ("1.1", "1.2"): _migrate_project_json_1_1_to_1_2,
        ("1.2", "1.3"): _migrate_project_json_1_2_to_1_3,
        ("1.3", "1.4"): _migrate_project_json_1_3_to_1_4,
        ("1.4", "1.5"): _migrate_project_json_1_4_to_1_5,
        ("1.5", "1.6"): _migrate_project_json_1_5_to_1_6,
        ("1.6", "1.7"): _migrate_project_json_1_6_to_1_7,
    }
)


def detect_project_json_schema_version(document: object) -> str:
    """Return the explicit schema version from a JSON root object."""

    if not isinstance(document, dict):
        raise JsonCompatibilityError(
            JsonCompatibilityReason.ROOT_NOT_OBJECT,
            "A raiz do arquivo JSON precisa ser um objeto.",
        )

    if "schema_version" not in document:
        raise JsonCompatibilityError(
            JsonCompatibilityReason.MISSING_SCHEMA_VERSION,
            "O campo schema_version esta ausente.",
        )

    version = document["schema_version"]
    if not isinstance(version, str):
        raise JsonCompatibilityError(
            JsonCompatibilityReason.INVALID_SCHEMA_VERSION_TYPE,
            "O campo schema_version precisa ser texto.",
        )

    return version


def migrate_project_json_document(
    document: JsonDocument,
    *,
    target_version: str = CURRENT_PROJECT_JSON_SCHEMA_VERSION,
    migrations: Mapping[MigrationKey, JsonMigration] = PROJECT_JSON_MIGRATIONS,
    max_steps: int = MAX_PROJECT_JSON_MIGRATION_STEPS,
) -> JsonDocument:
    """Return a migrated deep copy using only explicitly registered directions."""

    if max_steps < 0:
        raise ValueError("max_steps precisa ser maior ou igual a zero.")

    source_version = detect_project_json_schema_version(document)
    working_document = deepcopy(document)

    if source_version == target_version:
        return working_document

    path = _find_migration_path(
        source_version,
        target_version,
        migrations=migrations,
        max_steps=max_steps,
    )

    current_version = source_version
    for step_source, step_target in path:
        if current_version != step_source:
            raise JsonCompatibilityError(
                JsonCompatibilityReason.INVALID_MIGRATION_RESULT,
                "A cadeia de migracao ficou inconsistente.",
                source_version=current_version,
                target_version=step_target,
            )

        migration = migrations[(step_source, step_target)]
        migrated = migration(deepcopy(working_document))
        if not isinstance(migrated, dict):
            raise JsonCompatibilityError(
                JsonCompatibilityReason.INVALID_MIGRATION_RESULT,
                "Uma migracao precisa retornar um objeto JSON.",
                source_version=step_source,
                target_version=step_target,
            )

        migrated_version = detect_project_json_schema_version(migrated)
        if migrated_version != step_target:
            raise JsonCompatibilityError(
                JsonCompatibilityReason.INVALID_MIGRATION_RESULT,
                "Uma migracao retornou uma versao diferente da versao declarada.",
                source_version=step_source,
                target_version=step_target,
            )

        working_document = deepcopy(migrated)
        current_version = migrated_version

    if current_version != target_version:
        raise JsonCompatibilityError(
            JsonCompatibilityReason.INVALID_MIGRATION_RESULT,
            "A migracao nao atingiu a versao de destino.",
            source_version=current_version,
            target_version=target_version,
        )

    return working_document


def _find_migration_path(
    source_version: str,
    target_version: str,
    *,
    migrations: Mapping[MigrationKey, JsonMigration],
    max_steps: int,
) -> tuple[MigrationKey, ...]:
    graph = _build_migration_graph(migrations)
    _ensure_acyclic_migration_graph(graph)

    queue: deque[tuple[str, tuple[MigrationKey, ...]]] = deque([(source_version, ())])
    visited = {source_version}
    truncated_by_limit = False

    while queue:
        version, path = queue.popleft()
        destinations = sorted(graph.get(version, ()))

        if len(path) >= max_steps:
            if destinations:
                truncated_by_limit = True
            continue

        for destination in destinations:
            next_path = (*path, (version, destination))
            if destination == target_version:
                return next_path
            if destination in visited:
                continue
            visited.add(destination)
            queue.append((destination, next_path))

    if truncated_by_limit:
        raise JsonCompatibilityError(
            JsonCompatibilityReason.MIGRATION_STEP_LIMIT,
            "A cadeia de migracao excede o limite de etapas.",
            source_version=source_version,
            target_version=target_version,
        )

    raise JsonCompatibilityError(
        JsonCompatibilityReason.UNSUPPORTED_SCHEMA_VERSION,
        "A versao do arquivo JSON nao possui caminho de migracao suportado.",
        source_version=source_version,
        target_version=target_version,
    )


def _build_migration_graph(
    migrations: Mapping[MigrationKey, JsonMigration],
) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {}

    for (source_version, target_version), migration in migrations.items():
        if not source_version or not target_version:
            raise ValueError("Versoes de migracao nao podem ser vazias.")
        if not callable(migration):
            raise TypeError("Toda migracao registrada precisa ser chamavel.")
        graph.setdefault(source_version, set()).add(target_version)
        graph.setdefault(target_version, set())

    return graph


def _ensure_acyclic_migration_graph(graph: Mapping[str, set[str]]) -> None:
    visited: set[str] = set()
    active: set[str] = set()

    def visit(version: str) -> None:
        if version in active:
            raise JsonCompatibilityError(
                JsonCompatibilityReason.MIGRATION_CYCLE,
                "O registro de migracoes contem um ciclo.",
                source_version=version,
            )
        if version in visited:
            return

        active.add(version)
        for destination in sorted(graph.get(version, ())):
            visit(destination)
        active.remove(version)
        visited.add(version)

    for version in sorted(graph):
        visit(version)


__all__ = [
    "CURRENT_PROJECT_JSON_SCHEMA_VERSION",
    "MAX_PROJECT_JSON_MIGRATION_STEPS",
    "PROJECT_JSON_MIGRATIONS",
    "SUPPORTED_PROJECT_JSON_SCHEMA_VERSIONS",
    "JsonCompatibilityError",
    "JsonCompatibilityReason",
    "JsonDocument",
    "JsonMigration",
    "MigrationKey",
    "detect_project_json_schema_version",
    "migrate_project_json_document",
]
