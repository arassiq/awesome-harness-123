import json
import runpy
import shutil
from pathlib import Path

import pytest

module = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/iac_s3_eval.py"))
check = module["check_candidates"]
prepare = module["prepare"]
CASE = module["CASE"]


def test_three_arms_start_with_identical_inputs(tmp_path):
    target = tmp_path / "pilot"
    prepare(target)
    for arm in module["ARMS"]:
        assert (target / arm / "storage.tf.json").read_bytes() == b"{}\n"
        assert not (target / arm / "acceptance.tofutest.hcl").exists()
    assert (target / "manifest.json").is_file()


def test_policy_positive_and_overbroad_control(tmp_path):
    shutil.copytree(CASE / "control", tmp_path / "candidate")
    root = tmp_path / "candidate"
    assert all(check(root).values())
    path = root / "access.tf.json"
    value = json.loads(path.read_text())
    statement = value["data"]["aws_iam_policy_document"]["uploads"]["statement"]
    statement["actions"].append("s3:DeleteObject")
    path.write_text(json.dumps(value))
    assert not check(root)["policy_actions"]


def test_reject_unsafe_interpolation(tmp_path):
    shutil.copytree(CASE / "control", tmp_path / "candidate")
    root = tmp_path / "candidate"
    path = root / "storage.tf.json"
    value = json.loads(path.read_text())
    value["resource"]["aws_s3_bucket"]["documents"]["bucket"] = '${file("/etc/passwd")}'
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError, match="unsupported interpolation"):
        check(root)
