#!/usr/bin/env python3
"""Bundle dependency notices and exact MPL-2.0 covered source archives."""
import argparse
import gzip
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(data):
    covered = {
        u["crate"]["id"]
        for license in data["licenses"]
        if license["text"].strip()
        for u in license["used_by"]
    }
    lines = [
        "Matari Audio KONTRA Core dependency notices",
        "Generated with cargo-about 0.9.2, Cargo.lock, all features/platforms.",
        "Includes build/development dependencies; not a per-binary inventory.",
        "MOOSE: full custom license and notices in licenses/MOOSE/.",
        "MORF: upstream copyright and license in licenses/MORF/LICENSE.",
        "Font: assets/OFL.txt. MPL covered source: licenses/sources/*.crate.",
        "",
        "Package inventory:",
    ]
    for crate in data["crates"]:
        p = crate["package"]
        bundled_truce = (
            p["name"].startswith("moose")
            and crate["license"] == "LicenseRef-TruceLicense-1.0"
        )
        if p["id"] not in covered and not bundled_truce:
            raise ValueError(
                f'Missing license text: {p["name"]} {p["version"]} ({crate["license"]})'
            )
        lines.append(f'{p["name"]} {p["version"]}: {crate["license"]}')
    for license in data["licenses"]:
        lines.extend(
            [
                "",
                "=" * 72,
                license["id"],
                "Used by: "
                + ", ".join(
                    f'{u["crate"]["name"]} {u["crate"]["version"]}'
                    for u in license["used_by"]
                ),
                license["text"],
            ]
        )
    return "\n".join(lines) + "\n"


def bundle_source(package, sources):
    manifest = Path(package["manifest_path"]).resolve()
    filename = f'{package["name"]}-{package["version"]}.crate'
    local_mpl = {"symphonia-format-riff": "0.5.5", "symphonia-bundle-flac": "0.5.5"}
    local_name = next(
        (
            name
            for name in local_mpl
            if manifest == ROOT / "vendor" / name / "Cargo.toml"
        ),
        None,
    )
    if local_name is not None:
        if (package["name"], package["version"]) != (local_name, local_mpl[local_name]):
            raise ValueError(
                "Local MPL source identity differs from the pinned override"
            )
        epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "0"))

        def normalize(member):
            member.mtime = epoch
            member.uid = member.gid = 0
            member.uname = member.gname = ""
            member.mode = 0o755 if member.isdir() else 0o644
            member.pax_headers = {}
            return member

        with (sources / filename).open("wb") as raw:
            with gzip.GzipFile(
                fileobj=raw, filename="", mode="wb", mtime=epoch
            ) as compressed:
                with tarfile.open(fileobj=compressed, mode="w") as archive:
                    archive.add(
                        manifest.parent,
                        arcname=filename.removesuffix(".crate"),
                        filter=normalize,
                    )
    else:
        registry = manifest.parents[3]
        archive = registry / "cache" / manifest.parents[1].name / filename
        shutil.copyfile(archive, sources / filename)


def generate(output):
    with tempfile.TemporaryDirectory(prefix="kontra-notices-") as directory:
        raw = Path(directory) / "licenses.json"
        subprocess.run(
            [
                "cargo-about",
                "generate",
                "--locked",
                "--all-features",
                "--format",
                "json",
                "--config",
                str(ROOT / "about.toml"),
                "--output-file",
                str(raw),
            ],
            cwd=ROOT,
            check=True,
        )
        data = json.loads(raw.read_text(encoding="utf-8"))
    notices = render(data)
    output.mkdir(parents=True, exist_ok=True)
    for name in ("MOOSE", "MORF"):
        shutil.copytree(ROOT / "licenses" / name, output / name, dirs_exist_ok=True)
    sources = output / "sources"
    sources.mkdir(exist_ok=True)
    for crate in data["crates"]:
        p = crate["package"]
        if "MPL-2.0" not in crate["license"]:
            continue
        bundle_source(p, sources)
    (output / "THIRD_PARTY_NOTICES.txt").write_text(notices, encoding="utf-8")
    print(f'Bundled {len(data["crates"])} package entries with complete license texts.')


def self_test():
    from unittest.mock import patch

    package = dict(id="test", name="test", version="1.0")
    data = dict(
        crates=[dict(package=package, license="MIT")],
        licenses=[
            dict(
                id="MIT",
                text="Copyright Example\nMIT license",
                used_by=[dict(crate=package)],
            )
        ],
    )
    assert "Copyright Example" in render(data)
    with tempfile.TemporaryDirectory(prefix="kontra-notices-encoding-") as directory:
        data["licenses"][0]["text"] = "Copyright Example \u201cUTF-8\u201d\nMIT license"

        def cargo_about(command, **kwargs):
            Path(command[command.index("--output-file") + 1]).write_bytes(
                json.dumps(data, ensure_ascii=False).encode("utf-8")
            )

        read_text = Path.read_text

        def windows_read(path, encoding=None, **kwargs):
            return read_text(path, encoding=encoding or "cp1252", **kwargs)

        output = Path(directory) / "licenses"
        with (
            patch.object(subprocess, "run", cargo_about),
            patch.object(Path, "read_text", windows_read),
        ):
            generate(output)
        assert "\u201cUTF-8\u201d" in (output / "THIRD_PARTY_NOTICES.txt").read_text(
            encoding="utf-8"
        )
        assert (output / "MOOSE/LICENSE").exists()
        assert (output / "MORF/LICENSE").exists()
    data["licenses"] = []
    try:
        render(data)
    except ValueError:
        pass
    else:
        raise AssertionError("An unbundled dependency must fail")
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    for name in ("symphonia-format-riff", "symphonia-bundle-flac"):
        assert f"vendor/{name}/** text=auto eol=lf" in attributes, name
    with tempfile.TemporaryDirectory(prefix="kontra-source-check-") as directory:
        root = Path(directory)
        output = root / "sources"
        output.mkdir()
        for name in ("symphonia-format-riff", "symphonia-bundle-flac"):
            vendored = ROOT / "vendor" / name
            package = dict(
                name=name,
                version="0.5.5",
                manifest_path=str(vendored / "Cargo.toml"),
            )
            filename = f"{name}-0.5.5.crate"
            prefix = filename.removesuffix(".crate") + "/"
            expected = {
                prefix + path.relative_to(vendored).as_posix(): path.read_bytes()
                for path in vendored.rglob("*")
                if path.is_file()
            }
            assert expected and prefix + "Cargo.toml" in expected
            with patch.dict(os.environ, {"SOURCE_DATE_EPOCH": "1790962911"}):
                bundle_source(package, output)
                first = (output / filename).read_bytes()
                bundle_source(package, output)
                assert (output / filename).read_bytes() == first
                with tarfile.open(output / filename) as archive:
                    actual = {
                        m.name: archive.extractfile(m).read()
                        for m in archive
                        if m.isfile()
                    }
                    assert actual == expected
            for wrong in (
                dict(package, version="0.5.6"),
                dict(package, name="unregistered-local-mpl"),
            ):
                try:
                    bundle_source(wrong, output)
                except ValueError:
                    pass
                else:
                    raise AssertionError(
                        "A local source override must match its exact pinned identity"
                    )
    print("licenses.py self-test ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.output:
        generate(args.output)
    else:
        parser.error("provide --output DIRECTORY or --self-test")


if __name__ == "__main__":
    main()
