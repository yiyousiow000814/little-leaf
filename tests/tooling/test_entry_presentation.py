"""Presentation contracts against the retained, reviewed auth-only v2 source."""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from build.project_layout import render_shell
from build.build_firebase import auth_verification_html
from build.build_itch_trusted_preview import wrapper_html
from build.build_web import ROOT


class EntryPresentationTests(unittest.TestCase):
    def test_reviewed_google_auth_handlers_are_unchanged(self):
        baseline=(ROOT/'tools/auth_preview_pause/update/public/little_leaf_firebase_boot.mjs').read_text(encoding='utf-8')
        candidate=(ROOT/'platform/web/little_leaf_firebase_boot.mjs').read_text(encoding='utf-8')
        # Google sign-in remains the reviewed path. Runtime ownership is governed
        # by the focused boot/refresh behavior checks, not this historical text.
        login_path=lambda text:text[text.index('  button.onclick=async()=>{'):text.index('  if(!window.LittleLeafFirebaseSession)')]
        # Only UID feedback wraps the original confirmed sign-out wait/finally.
        candidate_login=login_path(candidate)
        for feedback in ["clearPublicUid();", "settingsActive=false;notifyUid();", "notifyUid();if(settingsActive && publicUidStatus==='unavailable')void loadPublicUid();"]:
            self.assertIn(feedback,candidate_login)
            candidate_login=candidate_login.replace(feedback,"",1)
        self.assertEqual(candidate_login,login_path(baseline))
        handler=lambda text:text[text.index('  button.onclick=async()=>{',text.index('async function verifyAuthOnly')):]
        self.assertEqual(handler(candidate),handler(baseline))

    def test_real_generated_pages_with_synthetic_auth_and_local_boundaries(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            origin='https://little-leaf-41e5d--itch-embed-test-0b0pnaf7.web.app'
            shell=render_shell(ROOT/'platform/web/little_leaf_shell.html').decode('utf-8').replace('$GODOT_URL','index.js')
            config=json.loads((ROOT/'platform/firebase/public-config.json').read_text())
            auth=folder/'auth.html';auth.write_text(auth_verification_html(shell,config,origin),encoding='utf-8')
            manifest=folder/'manifest.json';manifest.write_text(json.dumps({'runtime_origin':origin}))
            html=auth.read_text(encoding='utf-8')
            self.assertIn('Nunito',html);self.assertIn('SIL OPEN FONT LICENSE',html)
            self.assertIn('Game and saves remain paused.',html)
            self.assertEqual(len(re.findall(r'<script\b',html)),1)
            subprocess.run(['node','tests/persistence/firebase_auth_verification_pause.js',str(auth),str(manifest)],cwd=ROOT,check=True,timeout=30)
            wrapper=folder/'wrapper.html';wrapper.write_text(wrapper_html(shell,origin),encoding='utf-8')
            subprocess.run(['node','tests/tooling/itch_trusted_preview_entry.js',str(wrapper)],cwd=ROOT,check=True,timeout=30)


if __name__=='__main__':unittest.main()
