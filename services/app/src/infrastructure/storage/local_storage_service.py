from pathlib import Path
from typing import BinaryIO
from uuid import uuid4



class LocalStorageService:
    def __init__(self, base_path: Path) -> None:
        self.base_path = base_path

    async def upload(
        self,
        file: BinaryIO,
        filename: str,
        content_type: str,
    ) -> str:
        self.base_path.mkdir(parents=True, exist_ok=True)

        safe_filename = filename.replace("/", "_").replace("\\", "_")
        storage_key = f"{uuid4()}-{safe_filename}"
        destination = self.base_path / storage_key

        file.seek(0)

        with destination.open("wb") as output:
            output.write(file.read())

        return storage_key

    async def delete(self, storage_key: str) -> None:
        path = self.base_path / storage_key

        if path.exists():
            path.unlink()

    async def get_download_url(self, storage_key: str) -> str:
        return f"/storage/uploads/{storage_key}"