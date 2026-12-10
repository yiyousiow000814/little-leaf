"""Desktop download acceptance tests using qualified fixture archives."""

from pathlib import Path
import plistlib
import tempfile
import unittest
from unittest.mock import Mock, patch

from qualification import desktop_download_acceptance as acceptance
from release import desktop_archive as desktop
from release.firebase_release_gate import REPOSITORY
from tests.tooling.test_unified_delivery import TAG, common_fixture, UnifiedDeliveryTests, SYNTHETIC_ENGINE_COPYRIGHT
from hashlib import sha256


class DesktopDownloadAcceptanceTests(unittest.TestCase):
    def test_macos_runtime_checks_the_downloaded_signature_before_launch(self):
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            extracted = folder / "download"
            app = extracted / "LittleLeaf.app"
            executable = app / "Contents/MacOS/LittleLeafCafe"
            executable.parent.mkdir(parents=True)
            executable.write_bytes(b"fixture")
            (app / "Contents/Info.plist").write_bytes(plistlib.dumps({
                "CFBundleIdentifier": acceptance.BUNDLE_ID, "CFBundleVersion": "0.1.11",
                "CFBundleShortVersionString": "0.1.11", "CFBundleExecutable": executable.name,
            }))
            with patch.dict(acceptance.os.environ, {"RUNNER_ENVIRONMENT": "github-hosted"}), \
                    patch.object(acceptance.platform, "system", return_value="Darwin"), \
                    patch.object(acceptance.platform, "machine", return_value="arm64"), \
                    patch.object(acceptance, "command", return_value="arm64"), \
                    patch.object(acceptance, "verify_distribution", side_effect=RuntimeError("Gatekeeper refused")) as gate, \
                    patch.object(acceptance, "verify_ad_hoc", side_effect=ValueError("Invalid ad hoc signature")) as ad_hoc, \
                    patch.object(acceptance, "bundle_identity", return_value={"app": "same"}), \
                    patch.object(acceptance, "exercise", return_value=[20, 21]) as runtime:
                formal = {"developer_team_id": "TEAM", "signing": desktop.MACOS_DEVELOPER_ID}
                with self.assertRaisesRegex(RuntimeError, "Gatekeeper refused"):
                    acceptance.exercise_macos(extracted, folder, formal, TAG)
                gate.assert_called_once_with(app, "TEAM")
                runtime.assert_not_called()
                gate.side_effect = None
                self.assertEqual(acceptance.exercise_macos(extracted, folder, formal, TAG), [20, 21])
                self.assertEqual(runtime.call_args.args[0], executable)
                gate.reset_mock()
                runtime.reset_mock()
                experimental = {"signing": desktop.MACOS_AD_HOC}
                with self.assertRaisesRegex(ValueError, "Invalid ad hoc signature"):
                    acceptance.exercise_macos(extracted, folder, experimental, TAG)
                ad_hoc.assert_called_once_with(app)
                runtime.assert_not_called()
                gate.assert_not_called()

    def test_unnotarized_download_records_runtime_without_gatekeeper_acceptance(self):
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            target = desktop.MACOS_TARGET
            archive = UnifiedDeliveryTests().package(folder, target)
            evidence = {"tag": TAG, "asset": {"target": target, "bytes": archive.stat().st_size,
                        "sha256": desktop.digest(archive), "inventory": desktop.inventory(archive, target),
                        "signing": desktop.MACOS_AD_HOC, "notarization": "not requested",
                        "name": f"little-leaf-{TAG}-{target}-experimental-unnotarized.zip",
                        "distribution_label": "Experimental, unnotarized (ad hoc signed)"}}
            with patch.object(acceptance, "command"), patch.object(acceptance, "exercise_macos", return_value=[20, 21]) as runtime:
                report = acceptance.check_download(evidence, archive, folder)
            runtime.assert_called_once()
            self.assertEqual(report["status"], "runtime-accepted")
            self.assertEqual(report["downloaded_gatekeeper"], "not-tested-unnotarized")

    def test_authenticate_public_id_then_verify_downloaded_zip_before_runtime(self):
        digest = lambda data: sha256(data).hexdigest()
        target = "linux-x64"
        release = common_fixture()
        selection = {"common": release, "common_origin": {"run": {"created_at": "2026-12-10T00:00:00Z"}}}
        name = f"little-leaf-{TAG}-{target}.zip"
        url = f"https://github.com/{REPOSITORY}/releases/download/{TAG}/{name}"
        api = Mock()

        def download(endpoint, size, *, output):
            self.assertEqual((endpoint, size), (url, len(raw)))
            output.write_bytes(raw)
            return digest(raw)

        with tempfile.TemporaryDirectory() as scratch, patch.object(desktop, "ENGINE_COPYRIGHT_SHA256", digest(SYNTHETIC_ENGINE_COPYRIGHT)):
            folder = Path(scratch)
            fixture = UnifiedDeliveryTests().package(folder, target)
            raw = fixture.read_bytes()
            record = {"target": target, "status": "verified", "name": name, "url": url, "asset_id": 50, "release_id": 77,
                      "sha256": digest(raw), "bytes": len(raw), "inventory": desktop.inventory(fixture, target),
                      "qualification": release["release_plan"]["desktop"]["archives"][target]}
            with patch.object(acceptance, "qualified_archive", return_value=(fixture, dict(record))), \
                    patch.object(acceptance, "destination", return_value=77), \
                    patch.object(acceptance, "locate", side_effect=[50, 51]):
                with self.assertRaisesRegex(ValueError, "provider revision differs"):
                    acceptance.prepare(api, selection, target, folder, folder / "changed", download=download)
            with patch.object(acceptance, "qualified_archive", return_value=(fixture, dict(record))), \
                    patch.object(acceptance, "destination", return_value=77), \
                    patch.object(acceptance, "locate", return_value=50):
                evidence = acceptance.prepare(api, selection, target, folder, folder / "verified", download=download)
            output = folder / "verified/download.zip"
            with patch.object(acceptance, "exercise_x64", return_value=[10, 20]) as runtime:
                accepted = acceptance.check_download(evidence, output, folder / "runtime")
                self.assertEqual(accepted["status"], "runtime-accepted")
                self.assertIs(accepted["cold_reopen"], True)
                self.assertEqual(accepted["downloaded_gatekeeper"], "not-applicable")
                self.assertEqual(runtime.call_args.kwargs, {"restricted": True})
                output.write_bytes(b"x" * len(raw))
                with self.assertRaisesRegex(ValueError, "Runtime input differs"):
                    acceptance.check_download(evidence, output, folder / "tampered")
                runtime.assert_called_once()
