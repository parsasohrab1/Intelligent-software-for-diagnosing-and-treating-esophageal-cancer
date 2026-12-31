from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.evaluate_ipcl_patient_validation import load_manifest, sample_patient_members


class IpclManifestContractTests(unittest.TestCase):
    def test_explicit_patient_groups_and_deterministic_sample(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "manifest.csv"
            path.write_text("archive,member,patient_id,label\ntrain.tar.gz,normal/a_0.jpg,p1,0\ntrain.tar.gz,normal/b_0.jpg,p1,0\nval.tar.gz,abnormal/a_1.jpg,p2,1\n")
            groups, labels = load_manifest(path, {0: 2, 1: 1}, 2)
            self.assertEqual(labels, {"p1": 0, "p2": 1})
            self.assertEqual(len(sample_patient_members(groups, cap=1)), 2)
            self.assertEqual(len(sample_patient_members(groups, cap=64)), 3)
            with self.assertRaises(ValueError):
                load_manifest(path)  # Fixture is not the patient cohort.
            with path.open("a") as f:
                f.write("val.tar.gz,normal/c_0.jpg,p1,0\n")
            with self.assertRaises(ValueError):
                load_manifest(path, {0: 3, 1: 1}, 2)

    def test_conflicting_suffix_and_traversal_rejected(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "manifest.csv"
            for member in ("../a_0.jpg", "a_1.jpg"):
                path.write_text(f"archive,member,patient_id,label\ntrain.tar.gz,{member},p1,0\n")
                with self.assertRaises(ValueError):
                    load_manifest(path, {0: 1}, 1)


if __name__ == "__main__":
    unittest.main()
