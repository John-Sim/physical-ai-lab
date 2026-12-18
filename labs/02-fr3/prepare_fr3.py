"""Generate a simulation-only FR3 + two-finger hand from local models."""
import argparse
from copy import deepcopy
from pathlib import Path
import shutil
import tempfile
import xml.etree.ElementTree as ET

CACHE = Path.home() / ".cache" / "physical-ai-lab"
MODEL = CACHE / "fr3_hand.urdf"


def expand(repo):
    import xacro

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "franka_description"
        shutil.copytree(repo, root, ignore=shutil.ignore_patterns(".git", "meshes"))
        for file in root.rglob("*.xacro"):
            text = file.read_text()
            for pkg in ("franka_description", "$(arg description_pkg)", "${description_pkg}"):
                text = text.replace(f"$(find {pkg})", str(root))
            file.write_text(text)
        doc = xacro.process_file(str(root / "robots/fr3/fr3.urdf.xacro"),
                                 mappings={"hand": "false", "with_sc": "false",
                                           "include_self_collision_geometry": "false"})
        return ET.fromstring(doc.toxml())


def combine(arm, hand, repo, hand_dir):
    model = ET.Element("robot", name="fr3_hand")
    for i in range(9):
        link = arm.find(f"link[@name='fr3_link{i}']")
        if link is None:
            raise ValueError(f"Missing fr3_link{i}. Check the FR3 description version.")
        model.append(deepcopy(link))
        if i:
            joint = next(
                j for j in arm.findall("joint") if j.find("child").get("link") == f"fr3_link{i}")
            if joint.find("parent").get("link") != f"fr3_link{i-1}":
                raise ValueError("Unexpected FR3 kinematic chain")
            model.append(deepcopy(joint))
    for mesh in model.iter("mesh"):
        filename = mesh.get("filename").removeprefix("package://franka_description/")
        path = repo / filename
        if not path.is_file() and "/meshes/" in filename:
            path = repo / "meshes" / filename.split("/meshes/", 1)[1]
        if not path.is_file():
            raise FileNotFoundError(path)
        mesh.set("filename", str(path.resolve()))

    # Keep only the gripper, pads and TCP from ManiSkill's two-finger model.
    for node in hand:
        if node.tag not in ("link", "joint") or node.get("name", "").startswith(
                ("panda_link", "panda_joint")):
            continue
        node = deepcopy(node)
        if node.get("name") == "panda_hand_joint":
            node.find("parent").set("link", "fr3_link8")
        for mesh in node.iter("mesh"):
            mesh.set("filename", str((hand_dir / mesh.get("filename")).resolve(strict=True)))
        model.append(node)
    names = [j.get("name") for j in model.findall("joint") if j.get("type") != "fixed"]
    if names != [f"fr3_joint{i}" for i in range(1, 8)] + ["panda_finger_joint1", "panda_finger_joint2"]:
        raise ValueError(f"Unexpected active joints: {names}")
    return model


def save(model, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    srdf = ET.Element("robot", name="fr3_hand")
    for j in model.findall("joint"):
        ET.SubElement(srdf, "disable_collisions", link1=j.find("parent").get("link"),
                      link2=j.find("child").get("link"), reason="Adjacent")
    for root, path in [(model, output), (srdf, output.with_suffix(".srdf"))]:
        ET.indent(root)
        ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Local franka_description checkout")
    parser.add_argument("--urdf", type=Path, help="Already expanded FR3 arm URDF")
    args = parser.parse_args()
    from mani_skill import PACKAGE_ASSET_DIR

    hand_dir = Path(PACKAGE_ASSET_DIR) / "robots/panda"
    arm = ET.parse(args.urdf).getroot() if args.urdf else expand(args.repo.resolve())
    model = combine(arm, ET.parse(hand_dir / "panda_v2.urdf").getroot(), args.repo, hand_dir)
    save(model, MODEL)
    print("Generated", MODEL)
    for j in model.findall("joint"):
        if j.get("type") == "revolute":
            print(j.get("name"), j.find("limit").attrib)
