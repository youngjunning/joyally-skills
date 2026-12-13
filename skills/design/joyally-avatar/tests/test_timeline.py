import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_timeline.py'
spec = importlib.util.spec_from_file_location('timeline', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
BASE = {'duration': 2, 'fps': 30, 'audio_sha256': '0' * 64,
        'alignment': {'method': 'manual'},
        'mouth': [{'start': .2, 'end': .6, 'shape': 'aa'}],
        'silences': [{'start': 1, 'end': 1.5}]}


class TimelineTests(unittest.TestCase):
    def check(self, data):
        return module.audit(data, 2, '0' * 64)

    def test_valid_does_not_certify_perception(self):
        result = self.check(BASE)
        self.assertEqual(result['status'], 'pass')
        self.assertEqual(result['perceptual_sync'], 'not_evaluated')

    def test_changed_audio_invalidates_timing(self):
        data = copy.deepcopy(BASE); data['audio_sha256'] = '1' * 64
        self.assertEqual(self.check(data)['status'], 'fail')

    def test_silence_conflict_but_rest_allowed(self):
        data = copy.deepcopy(BASE)
        data['mouth'] = [{'start': 1.1, 'end': 1.3, 'shape': 'aa'}]
        self.assertEqual(self.check(data)['status'], 'fail')
        data['mouth'][0]['shape'] = 'rest'
        self.assertEqual(self.check(data)['status'], 'pass')

    def test_invalid_numeric_values(self):
        for value in [float('nan'), float('inf'), True, -1, '2', 10**400]:
            data = copy.deepcopy(BASE); data['mouth'][0]['start'] = value
            self.assertEqual(self.check(data)['status'], 'fail')

    def test_overlap_and_audio_truncation(self):
        data = copy.deepcopy(BASE)
        data['mouth'].append({'start': .5, 'end': .9, 'shape': 'ih'})
        self.assertEqual(self.check(data)['status'], 'fail')
        data = copy.deepcopy(BASE); data['duration'] = 1.5
        self.assertEqual(self.check(data)['status'], 'fail')

    def test_amplitude_only_remains_preview(self):
        data = copy.deepcopy(BASE); data['alignment']['method'] = 'amplitude_only'
        self.assertTrue(self.check(data)['warnings'])

    def test_malformed_channels_and_alignment_fail_without_crashing(self):
        data = copy.deepcopy(BASE); data['alignment']['method'] = []
        self.assertEqual(self.check(data)['status'], 'fail')
        data = copy.deepcopy(BASE); data['mouth'][0]['shape'] = {}
        self.assertEqual(self.check(data)['status'], 'fail')
        self.assertEqual(self.check([])['status'], 'fail')

    def test_cli_reads_actual_wav_and_rejects_changed_file(self):
        with tempfile.TemporaryDirectory() as folder:
            audio = Path(folder) / 'voice.wav'; timeline = Path(folder) / 'timeline.json'
            with wave.open(str(audio), 'wb') as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(8000)
                f.writeframes(b'\0\0' * 16000)
            data = copy.deepcopy(BASE)
            data['audio_sha256'] = hashlib.sha256(audio.read_bytes()).hexdigest()
            timeline.write_text(json.dumps(data))
            command = [sys.executable, str(SCRIPT), str(timeline), '--audio', str(audio)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data['audio_sha256'] = '0' * 64; timeline.write_text(json.dumps(data))
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
            timeline.write_text('{')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)


if __name__ == '__main__':
    unittest.main()
