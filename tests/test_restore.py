from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from mongobackup import restore, shell


class RestoreTest(TestCase):
    @patch("mongobackup.backups.mongorestore")
    def test_restore_with_portable_tar_options(self, mongorestore):
        with TemporaryDirectory() as tmp:
            dump = Path(tmp) / "dump"
            output = Path(tmp) / "restored"
            (dump / "example").mkdir(parents=True)
            (dump / "example" / "items.bson").write_bytes(b"sample")
            archive = shell.tarbz(str(dump), str(Path(tmp) / "backup"), silent=True)

            with patch.object(shell, "call", wraps=shell.call) as extract:
                restore("user", "password", archive, str(output), cleanup=False, silent=True)

            # GNU tar accepts this flag, but macOS tar rejects it.
            self.assertNotIn("--atime-preserve", extract.call_args[0][0])
            self.assertEqual((output / "example" / "items.bson").read_bytes(), b"sample")
            mongorestore.assert_called_once_with("user", "password", str(output),
                                                drop_database=False, silent=True)
