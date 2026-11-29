#!/usr/bin/env python3
"""Check local VRM source cues against a final PCM WAV; never certify lip sync."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import wave


def number(value):
    try:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    except OverflowError:
        return False


def audit(data, audio_duration, audio_sha256):
    errors, warnings = [], []
    if not isinstance(data, dict):
        return {'status': 'fail', 'errors': ['timeline must be an object'], 'warnings': []}
    duration, fps = data.get('duration'), data.get('fps')
    if not number(duration) or duration <= 0:
        errors.append('duration must be finite and positive')
    if not number(fps) or fps <= 0:
        errors.append('fps must be finite and positive')
    digest = data.get('audio_sha256')
    if not isinstance(digest, str) or not re.fullmatch(r'[a-fA-F0-9]{64}', digest):
        errors.append('audio_sha256 must contain the actual SHA-256')
    elif digest.lower() != audio_sha256:
        errors.append('audio fingerprint changed; regenerate/review timing')
    alignment = data.get('alignment')
    method = alignment.get('method') if isinstance(alignment, dict) else None
    if not isinstance(method, str) or method not in {'manual', 'phoneme_aligned', 'amplitude_only'}:
        errors.append('alignment.method is missing or unsupported')
    if method == 'amplitude_only':
        warnings.append('amplitude-only preview is not phoneme alignment')
    valid_duration = number(duration) and duration > 0
    if valid_duration and number(fps) and fps > 0 and audio_duration > duration + 1 / fps:
        errors.append('timeline would truncate audio by more than one frame')

    def intervals(name):
        rows = data.get(name)
        if not isinstance(rows, list):
            errors.append(f'{name} must be a list')
            return []
        accepted, previous_end = [], -1.0
        for i, row in enumerate(rows):
            start = row.get('start') if isinstance(row, dict) else None
            end = row.get('end') if isinstance(row, dict) else None
            if not number(start) or not number(end) or start < 0 or end <= start:
                errors.append(f'{name}[{i}] has invalid interval')
                continue
            if valid_duration and end > duration + 1e-8:
                errors.append(f'{name}[{i}] exceeds timeline duration')
            if end > audio_duration + 1e-8:
                errors.append(f'{name}[{i}] exceeds audio duration')
            if start < previous_end - 1e-8:
                errors.append(f'{name}[{i}] is unordered or overlaps preceding interval')
            previous_end = end
            accepted.append(row)
        return accepted

    mouth, silences = intervals('mouth'), intervals('silences')
    if not mouth:
        errors.append('no valid mouth source cues')
    for i, cue in enumerate(mouth):
        if not isinstance(cue.get('shape'), str) or cue.get('shape') not in {'aa', 'ih', 'ou', 'ee', 'oh', 'rest'}:
            errors.append(f'mouth[{i}] has unsupported shape')
        if cue.get('shape') != 'rest':
            for silence in silences:
                if min(cue['end'], silence['end']) - max(cue['start'], silence['start']) > 1e-8:
                    errors.append(f'mouth[{i}] opens during declared silence')
                    break
    return {'status': 'fail' if errors else 'pass', 'errors': errors, 'warnings': warnings,
            'scope': 'source_cue_structure_and_audio_identity_only',
            'audio_duration': audio_duration, 'audio_sha256': audio_sha256,
            'perceptual_sync': 'not_evaluated'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('timeline', type=Path)
    parser.add_argument('--audio', type=Path, required=True, help='final local PCM WAV')
    args = parser.parse_args()
    try:
        data = json.loads(args.timeline.read_text(encoding='utf-8'))
        digest = hashlib.sha256()
        with args.audio.open('rb') as source:
            for block in iter(lambda: source.read(1024 * 1024), b''):
                digest.update(block)
        with wave.open(str(args.audio), 'rb') as source:
            duration = source.getnframes() / source.getframerate()
        result = audit(data, duration, digest.hexdigest())
    except (OSError, ValueError, wave.Error, EOFError) as error:
        print(json.dumps({'status': 'unreadable', 'error': str(error)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
