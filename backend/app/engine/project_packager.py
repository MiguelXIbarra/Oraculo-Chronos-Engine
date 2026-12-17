"""
Oráculo Chronos Project Packager (ST IA)
Bundles all modernized project files and streams authentic extracted binary web assets
(images, logos, fonts) into a production-ready ZIP or workspace directory.
"""
import io
import os
import zipfile
from typing import List, Optional
from pydantic import BaseModel
from app.engine.legacy_deep_extractor import (
    find_source_zip,
    IGNORED_ASSET_DIRS,
    resolve_zip_asset_target,
)


class GeneratedFile(BaseModel):
    path: str
    content: str
    description: str = ""
    language: str = "text"


def _iter_binary_assets(
    source_zip_filename: Optional[str],
    project_name: str,
    arch_mode: str,
    source_dir: Optional[str] = None,
    public_subdir: str = "public",
):
    """Yield (target_zip_path, raw_bytes) for clean web images and fonts from cached source ZIP or Git checkout."""
    if arch_mode == "backend_only":
        return

    prefix = f"frontend/{public_subdir}" if arch_mode == "fullstack" else public_subdir
    seen = set()

    src_zip = find_source_zip(source_zip_filename, project_name) if source_zip_filename or project_name else None
    if src_zip:
        with zipfile.ZipFile(src_zip, "r") as src_zf:
            for info in src_zf.infolist():
                if info.is_dir():
                    continue
                parts = {p.lower() for p in info.filename.replace("\\", "/").split("/") if p}
                if parts & IGNORED_ASSET_DIRS:
                    continue
                rel_target = resolve_zip_asset_target(info.filename)
                if rel_target:
                    target_path = f"{prefix}/{rel_target}"
                    if target_path not in seen:
                        seen.add(target_path)
                        yield target_path, src_zf.read(info.filename)
        return

    if source_dir and os.path.isdir(source_dir):
        for cur_root, dirs, files in os.walk(source_dir):
            dirs[:] = [d for d in dirs if d.lower() not in IGNORED_ASSET_DIRS and not d.startswith(".")]
            for fname in files:
                full = os.path.join(cur_root, fname)
                rel = os.path.relpath(full, source_dir).replace("\\", "/")
                rel_target = resolve_zip_asset_target(rel)
                if rel_target:
                    target_path = f"{prefix}/{rel_target}"
                    if target_path not in seen:
                        seen.add(target_path)
                        with open(full, "rb") as f:
                            yield target_path, f.read()


class ProjectPackager:
    def create_zip_bundle(
        self,
        files: List[GeneratedFile],
        source_zip_filename: Optional[str] = None,
        project_name: str = "",
        architecture_mode: str = "fullstack",
        source_dir: Optional[str] = None,
        public_subdir: str = "public",
    ) -> bytes:
        zip_buffer = io.BytesIO()
        written_paths = set()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for f in files:
                clean_p = f.path.lstrip("/\\").replace("\\", "/")
                if clean_p not in written_paths:
                    written_paths.add(clean_p)
                    zip_file.writestr(clean_p, f.content)

            for asset_path, asset_bytes in _iter_binary_assets(
                source_zip_filename,
                project_name,
                architecture_mode or "fullstack",
                source_dir=source_dir,
                public_subdir=public_subdir or "public",
            ):
                if asset_path not in written_paths:
                    written_paths.add(asset_path)
                    zip_file.writestr(asset_path, asset_bytes)

        zip_buffer.seek(0)
        return zip_buffer.getvalue()

    def write_to_directory(
        self,
        files: List[GeneratedFile],
        target_dir: str,
        source_zip_filename: Optional[str] = None,
        project_name: str = "",
        architecture_mode: str = "fullstack",
        source_dir: Optional[str] = None,
        public_subdir: str = "public",
    ) -> int:
        count = 0
        for f in files:
            dest = os.path.join(target_dir, f.path.lstrip("/\\").replace("/", os.sep))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w", encoding="utf-8") as out:
                out.write(f.content)
            count += 1

        for asset_path, asset_bytes in _iter_binary_assets(
            source_zip_filename,
            project_name,
            architecture_mode or "fullstack",
            source_dir=source_dir,
            public_subdir=public_subdir or "public",
        ):
            dest = os.path.join(target_dir, asset_path.replace("/", os.sep))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as out:
                out.write(asset_bytes)
            count += 1
        return count


project_packager = ProjectPackager()
