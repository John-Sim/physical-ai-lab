"""Prepare a temporary collision-only URDF for MPlib 0.1.1."""
from contextlib import contextmanager
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET


def build_planner_model(source, directory):
    import trimesh

    source = Path(source).resolve(strict=True)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "planner.urdf"
    tree = ET.parse(source)
    for link in tree.findall("link"):
        for visual in link.findall("visual"):
            link.remove(visual)

    assets = {}
    for mesh in tree.iter("mesh"):
        path = (source.parent / mesh.attrib["filename"]).resolve(strict=True)
        if path not in assets:
            if path.suffix.lower() != ".stl":
                raise ValueError(f"Expected STL collision mesh, got {path.name}")
            dest = directory / f"collision_{len(assets):02d}.stl"
            shutil.copyfile(path, dest)
            # convex=True in MPlib 0.1.1 appends this exact suffix.
            hull = Path(str(dest) + ".convex.stl")
            supplied = Path(str(path) + ".convex.stl")
            if supplied.is_file() and supplied.stat().st_size:
                shutil.copyfile(supplied, hull)
            else:
                surface = trimesh.load_mesh(str(path), file_type="stl")
                surface.convex_hull.export(str(hull), file_type="stl")
            assets[path] = dest.name
        mesh.set("filename", assets[path])
    shutil.copyfile(source.with_suffix(".srdf"), target.with_suffix(".srdf"))
    tree.write(target, encoding="utf-8", xml_declaration=True)
    print(f"Planner model ready: {len(assets)} collision meshes", flush=True)
    return target


@contextmanager
def planner_assets(agent):
    original = agent.urdf_path
    with TemporaryDirectory(prefix="fr3_mplib_") as folder:
        model = build_planner_model(original, folder)
        try:
            agent.urdf_path = str(model)
            yield
        finally:
            agent.urdf_path = original
