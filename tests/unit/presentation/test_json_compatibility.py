"""Tests for local project JSON compatibility and directed migrations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast

import pytest

from eletrocopilot.presentation.streamlit.json_compatibility import (
    CURRENT_PROJECT_JSON_SCHEMA_VERSION,
    PROJECT_JSON_MIGRATIONS,
    SUPPORTED_PROJECT_JSON_SCHEMA_VERSIONS,
    JsonCompatibilityError,
    JsonCompatibilityReason,
    JsonDocument,
    JsonMigration,
    MigrationKey,
    detect_project_json_schema_version,
    migrate_project_json_document,
)


def _document(version: str = "1.0") -> JsonDocument:
    return {
        "schema_version": version,
        "project": {
            "nome": "Projeto sintetico",
            "ambientes": [{"nome": "Sala"}],
        },
    }


def _migration_to(target_version: str) -> JsonMigration:
    def migrate(document: JsonDocument) -> JsonDocument:
        document["schema_version"] = target_version
        return document

    return migrate


def test_public_compatibility_contract_supports_1_0_through_1_7() -> None:
    assert CURRENT_PROJECT_JSON_SCHEMA_VERSION == "1.7"
    assert frozenset({"1.0", "1.1", "1.2", "1.3", "1.4", "1.5", "1.6", "1.7"}) == (
        SUPPORTED_PROJECT_JSON_SCHEMA_VERSIONS
    )
    assert set(PROJECT_JSON_MIGRATIONS) == {
        ("1.0", "1.1"),
        ("1.1", "1.2"),
        ("1.2", "1.3"),
        ("1.3", "1.4"),
        ("1.4", "1.5"),
        ("1.5", "1.6"),
        ("1.6", "1.7"),
    }


def test_production_migration_registry_is_immutable() -> None:
    mutable_view = cast(dict[MigrationKey, JsonMigration], PROJECT_JSON_MIGRATIONS)

    with pytest.raises(TypeError):
        mutable_view[("0.9", "1.0")] = _migration_to("1.0")


def test_detect_project_json_schema_version_returns_explicit_text() -> None:
    assert detect_project_json_schema_version(_document()) == "1.0"


def test_detect_project_json_schema_version_rejects_non_object_root() -> None:
    with pytest.raises(JsonCompatibilityError) as exc_info:
        detect_project_json_schema_version([])

    assert exc_info.value.reason == JsonCompatibilityReason.ROOT_NOT_OBJECT


def test_detect_project_json_schema_version_rejects_missing_version() -> None:
    with pytest.raises(JsonCompatibilityError) as exc_info:
        detect_project_json_schema_version({"project": {}})

    assert exc_info.value.reason == JsonCompatibilityReason.MISSING_SCHEMA_VERSION


@pytest.mark.parametrize("version", [1, 1.0, True, None, []])
def test_detect_project_json_schema_version_rejects_wrong_type(
    version: object,
) -> None:
    with pytest.raises(JsonCompatibilityError) as exc_info:
        detect_project_json_schema_version({"schema_version": version, "project": {}})

    assert exc_info.value.reason == JsonCompatibilityReason.INVALID_SCHEMA_VERSION_TYPE


def test_current_version_is_a_deep_copy_no_op() -> None:
    original = _document("1.7")
    migrated = migrate_project_json_document(original)

    assert migrated == original
    assert migrated is not original
    assert migrated["project"] is not original["project"]


def test_production_migration_1_0_to_1_1_only_bumps_version() -> None:
    original = _document("1.0")
    migrated = migrate_project_json_document(
        original,
        target_version="1.1",
    )

    assert migrated["schema_version"] == "1.1"
    assert migrated["project"] == original["project"]
    assert original["schema_version"] == "1.0"
    assert migrated is not original
    assert migrated["project"] is not original["project"]

    project = migrated["project"]
    assert isinstance(project, dict)
    assert "sistema_alimentacao" not in project


@pytest.mark.parametrize("source_version", ["0.9", "1.8", "2.0"])
def test_unregistered_version_is_rejected(source_version: str) -> None:
    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(_document(source_version))

    assert exc_info.value.reason == JsonCompatibilityReason.UNSUPPORTED_SCHEMA_VERSION
    assert exc_info.value.source_version == source_version
    assert exc_info.value.target_version == CURRENT_PROJECT_JSON_SCHEMA_VERSION


def test_one_directed_migration_reaches_target() -> None:
    migrations: Mapping[MigrationKey, JsonMigration] = {
        ("alpha", "1.0"): _migration_to("1.0")
    }

    migrated = migrate_project_json_document(
        _document("alpha"),
        target_version="1.0",
        migrations=migrations,
    )

    assert migrated["schema_version"] == "1.0"


def test_two_step_chain_is_applied_in_registered_direction() -> None:
    calls: list[str] = []

    def alpha_to_beta(document: JsonDocument) -> JsonDocument:
        calls.append("alpha->beta")
        document["schema_version"] = "beta"
        document["alpha_migrated"] = True
        return document

    def beta_to_current(document: JsonDocument) -> JsonDocument:
        calls.append("beta->1.0")
        document["schema_version"] = "1.0"
        document["beta_migrated"] = True
        return document

    migrations: Mapping[MigrationKey, JsonMigration] = {
        ("alpha", "beta"): alpha_to_beta,
        ("beta", "1.0"): beta_to_current,
    }

    migrated = migrate_project_json_document(
        _document("alpha"),
        target_version="1.0",
        migrations=migrations,
    )

    assert calls == ["alpha->beta", "beta->1.0"]
    assert migrated["schema_version"] == "1.0"
    assert migrated["alpha_migrated"] is True
    assert migrated["beta_migrated"] is True


def test_unregistered_reverse_direction_is_not_inferred() -> None:
    migrations: Mapping[MigrationKey, JsonMigration] = {
        ("alpha", "1.0"): _migration_to("1.0")
    }

    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(
            _document("1.0"),
            target_version="alpha",
            migrations=migrations,
        )

    assert exc_info.value.reason == JsonCompatibilityReason.UNSUPPORTED_SCHEMA_VERSION


def test_cycle_in_registry_is_rejected() -> None:
    migrations: Mapping[MigrationKey, JsonMigration] = {
        ("alpha", "beta"): _migration_to("beta"),
        ("beta", "alpha"): _migration_to("alpha"),
    }

    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(
            _document("alpha"),
            target_version="1.0",
            migrations=migrations,
        )

    assert exc_info.value.reason == JsonCompatibilityReason.MIGRATION_CYCLE


def test_migration_does_not_modify_original_document() -> None:
    original = _document("alpha")

    def mutating_migration(document: JsonDocument) -> JsonDocument:
        document["schema_version"] = "1.0"
        project = cast(dict[str, object], document["project"])
        project["nome"] = "Alterado na copia"
        return document

    migrated = migrate_project_json_document(
        original,
        target_version="1.0",
        migrations={("alpha", "1.0"): mutating_migration},
    )

    assert original["schema_version"] == "alpha"
    assert cast(dict[str, object], original["project"])["nome"] == ("Projeto sintetico")
    assert cast(dict[str, object], migrated["project"])["nome"] == ("Alterado na copia")


def test_migration_must_return_an_object() -> None:
    def invalid_migration(_document: JsonDocument) -> JsonDocument:
        return cast(JsonDocument, ["invalido"])

    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(
            _document("alpha"),
            target_version="1.0",
            migrations={("alpha", "1.0"): invalid_migration},
        )

    assert exc_info.value.reason == JsonCompatibilityReason.INVALID_MIGRATION_RESULT


def test_migration_must_declare_expected_destination_version() -> None:
    def wrong_version(document: JsonDocument) -> JsonDocument:
        document["schema_version"] = "outra"
        return document

    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(
            _document("alpha"),
            target_version="1.0",
            migrations={("alpha", "1.0"): wrong_version},
        )

    assert exc_info.value.reason == JsonCompatibilityReason.INVALID_MIGRATION_RESULT
    assert exc_info.value.target_version == "1.0"


def test_migration_step_limit_is_enforced() -> None:
    migrations: Mapping[MigrationKey, JsonMigration] = {
        ("alpha", "beta"): _migration_to("beta"),
        ("beta", "1.0"): _migration_to("1.0"),
    }

    with pytest.raises(JsonCompatibilityError) as exc_info:
        migrate_project_json_document(
            _document("alpha"),
            target_version="1.0",
            migrations=migrations,
            max_steps=1,
        )

    assert exc_info.value.reason == JsonCompatibilityReason.MIGRATION_STEP_LIMIT


def test_negative_step_limit_is_rejected_as_programming_error() -> None:
    with pytest.raises(ValueError, match="max_steps"):
        migrate_project_json_document(_document(), max_steps=-1)


def test_production_migration_1_0_to_1_2_does_not_invent_new_fields() -> None:
    original = _document("1.0")
    migrated = migrate_project_json_document(original, target_version="1.2")

    assert migrated["schema_version"] == "1.2"
    assert migrated["project"] == original["project"]
    assert "plano_ligacoes_circuitos" not in migrated
    assert original["schema_version"] == "1.0"


def test_production_migration_1_1_to_1_2_does_not_invent_plan() -> None:
    original = _document("1.1")
    migrated = migrate_project_json_document(original, target_version="1.2")

    assert migrated["schema_version"] == "1.2"
    assert migrated["project"] == original["project"]
    assert "plano_ligacoes_circuitos" not in migrated


def test_production_migration_1_2_to_1_3_preserves_all_existing_inputs() -> None:
    original = _document("1.2")
    migrated = migrate_project_json_document(original, target_version="1.3")

    assert migrated["schema_version"] == "1.3"
    assert migrated["project"] == original["project"]
    assert original["schema_version"] == "1.2"
