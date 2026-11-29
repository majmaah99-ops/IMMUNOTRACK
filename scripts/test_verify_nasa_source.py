import csv
import io
import pathlib
import tempfile
import unittest
from types import SimpleNamespace
from verify_nasa_source import (
    EXPECTED_C001, N_COL, L_COL, validate_cbc, perform, digest,
)


def synthetic_cbc(rows=None):
    """Tiny invented fixture using the known column structure, not NASA raw data."""
    values = rows if rows is not None else [(name, n, l) for name, (n, l) in EXPECTED_C001.items()]
    data = io.StringIO()
    writer = csv.DictWriter(data, fieldnames=["Sample Name", N_COL, L_COL])
    writer.writeheader()
    for name, n, l in values:
        writer.writerow({"Sample Name": name, N_COL: n, L_COL: l})
    return ("\ufeff" + data.getvalue()).encode("utf-8")


class CBCProvenanceTests(unittest.TestCase):
    def test_cbc_sample_parser_extracts_four_rows_and_ratio(self):
        d = validate_cbc(synthetic_cbc())
        self.assertEqual(set(d), set(EXPECTED_C001))
        self.assertEqual(d["C001_whole-blood_L-3_cbc"]["nlr"], 3570 / 2667)

    def test_cbc_missing_columns_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "columns"):
            validate_cbc(b"Sample Name,neutrophils,lymphocytes\nC001,2,1")

    def test_cbc_duplicate_target_id_rejected(self):
        rows = [(name,n,l) for name, (n,l) in EXPECTED_C001.items()]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_cbc(synthetic_cbc(rows + [rows[0]]))

    def test_cbc_missing_target_id_rejected(self):
        rows = [(name,n,l) for name, (n,l) in list(EXPECTED_C001.items())[:-1]]
        with self.assertRaisesRegex(ValueError, "Missing"):
            validate_cbc(synthetic_cbc(rows))

    def test_cbc_mismatch_rejected(self):
        rows = [(name,n+1,l) if i==0 else (name,n,l)
                for i,(name,(n,l)) in enumerate(EXPECTED_C001.items())]
        with self.assertRaisesRegex(ValueError, "mismatch"):
            validate_cbc(synthetic_cbc(rows))

    def test_nlr_counts_must_be_finite_positive_lymphocytes(self):
        rows = [(name,n,0) if i==0 else (name,n,l)
                for i,(name,(n,l)) in enumerate(EXPECTED_C001.items())]
        with self.assertRaisesRegex(ValueError, "Invalid"):
            validate_cbc(synthetic_cbc(rows))

    def test_local_file_byte_equality_does_not_claim_nasa_authenticity(self):
        data=synthetic_cbc()
        with tempfile.TemporaryDirectory() as tmp:
            nasa=pathlib.Path(tmp)/"locally_named_nasa.csv"
            mirror=pathlib.Path(tmp)/"locally_named_mirror.csv"
            nasa.write_bytes(data)
            mirror.write_bytes(data)
            r=perform(SimpleNamespace(nasa_file=str(nasa), download_official=False,
                                      mirror_file=str(mirror),fetch_mirror=False))
            self.assertEqual(r["mirror_equality"],"BYTE_FOR_BYTE_MATCH")
            self.assertEqual(r["status"],"PARTIAL_ONLY")
            self.assertEqual(r["primary_authenticity"],"LOCAL_ORIGIN_UNVERIFIED")
            self.assertEqual(r["primary_sha256"],digest(data))

    def test_local_file_differing_bytes_mark_mismatch(self):
        data=synthetic_cbc()
        with tempfile.TemporaryDirectory() as tmp:
            nasa=pathlib.Path(tmp)/"nasa.csv"
            mirror=pathlib.Path(tmp)/"mirror.csv"
            nasa.write_bytes(data)
            mirror.write_bytes(data.replace(b"\r\n",b"\n"))
            r=perform(SimpleNamespace(nasa_file=str(nasa), download_official=False,
                                      mirror_file=str(mirror), fetch_mirror=False))
            self.assertEqual(r["mirror_equality"],"MISMATCH")
            self.assertEqual(r["status"],"PARTIAL_ONLY")


if __name__ == "__main__":
    unittest.main()
