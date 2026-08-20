"""PostgreSQL-backed dataset repository."""

from typing import cast

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.datasets import (
    Dataset,
    DatasetVersionAlreadyExistsError,
    JsonValue,
)
from src.infrastructure.persistence.models.dataset import DatasetModel


class SqlAlchemyDatasetRepository:
    """Persist immutable dataset versions through an async session."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        project_id: int,
        name: str,
        version: str,
        description: str | None,
        metadata: dict[str, JsonValue],
    ) -> Dataset:
        model = DatasetModel(
            project_id=project_id,
            name=name,
            version=version,
            description=description,
            dataset_metadata=cast(dict[str, object], metadata),
        )
        self._session.add(model)

        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            if await self._version_exists(project_id, name, version):
                raise DatasetVersionAlreadyExistsError(
                    project_id,
                    name,
                    version,
                ) from error
            raise

        await self._session.refresh(model)
        return self._to_domain(model)

    async def list_by_project(self, project_id: int) -> list[Dataset]:
        result = await self._session.scalars(
            select(DatasetModel)
            .where(DatasetModel.project_id == project_id)
            .order_by(DatasetModel.id)
        )
        return [self._to_domain(model) for model in result]

    async def get(self, dataset_id: int) -> Dataset | None:
        model = await self._session.get(DatasetModel, dataset_id)
        return None if model is None else self._to_domain(model)

    async def _version_exists(
        self,
        project_id: int,
        name: str,
        version: str,
    ) -> bool:
        dataset_id = await self._session.scalar(
            select(DatasetModel.id).where(
                DatasetModel.project_id == project_id,
                DatasetModel.name == name,
                DatasetModel.version == version,
            )
        )
        return dataset_id is not None

    @staticmethod
    def _to_domain(model: DatasetModel) -> Dataset:
        return Dataset(
            id=model.id,
            project_id=model.project_id,
            name=model.name,
            version=model.version,
            description=model.description,
            created_at=model.created_at,
            metadata=cast(dict[str, JsonValue], model.dataset_metadata),
        )
