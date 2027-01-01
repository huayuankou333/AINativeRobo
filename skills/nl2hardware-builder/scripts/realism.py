"""R1 evidence preflight. Never executes a submission or certifies a simulation."""
import hashlib
import math
from pathlib import Path


TRIALS = ('firmware', 'drive', 'sensor', 'environment')
STEPS = ('sensor', 'read', 'output', 'power', 'plant', 'feedback', 'reread')


def template():
    return dict(profile='R1', controller='', simulation='', target='', elf='', build='',
                boot='', cad='', views='', assembly='', bom='', models=[], mechanisms=[],
                traces={k: dict(change='', quantity='', unit='', tolerance=None,
                                baseline='', intervention='', restored='') for k in TRIALS})


def check(root, task, design, read):
    errors = []
    root = root.resolve()

    def require(ok, label):
        if not ok:
            errors.append(label)
        return bool(ok)

    def text(s):
        return isinstance(s, str) and bool(s.strip())

    def file(rel, label):
        if not text(rel) or Path(rel).anchor:
            errors.append(label + ': missing relative file')
            return None
        path = (root / rel).resolve()
        if require(root in path.parents and path.is_file() and path.stat().st_size,
                   label + ': missing, empty or outside dossier'):
            return path

    def load(rel, label):
        path = file(rel, label)
        return read(path) if path else {}

    def index(items, label):
        result = {}
        if require(isinstance(items, list) and items, 'empty ' + label):
            for item in items:
                key = item.get('id')
                if require(text(key) and key not in result, label + ': invalid/duplicate id'):
                    result[key] = item
        return result

    def number(x):
        return type(x) in (float, int) and math.isfinite(x)

    def inspect():
        m = task['mcu']
        require(m.get('level') == 'target' and m.get('driver_scope') == 'solver',
                'bare-metal ARM target with solver drivers required')
        data = load('reports/realism-' + design + '.json', 'R1 ' + design)
        if not require(data, 'missing R1 evidence'):
            return
        for key, val in [('profile', 'R1'), ('controller', 'arm-bare-metal'),
                         ('simulation', 'forward')]:
            require(data.get(key) == val, key + ' must be ' + val)
        require(text(data.get('target')) and data['target'] == m.get('target'), 'target mismatch')
        for kind in ('build', 'boot', 'cad', 'views', 'assembly'):
            file(data.get(kind), kind)
        elf = file(data.get('elf'), 'ARM ELF')
        digest = None
        if elf:
            binary = elf.read_bytes()
            digest = hashlib.sha256(binary).hexdigest()
            # ELF executable, EM_ARM or EM_AARCH64. This is not an instruction test.
            endian = 'little' if binary[5:6] == b'\x01' else 'big'
            require(len(binary) >= 52 and binary[:4] == b'\x7fELF' and binary[5] in (1, 2)
                    and int.from_bytes(binary[16:18], endian) == 2
                    and (binary[4], int.from_bytes(binary[18:20], endian)) in ((1, 40), (2, 183)),
                    'not an ARM executable ELF')

        bom = index(load(data.get('bom'), 'as-built BOM'), 'BOM')
        models = index(data.get('models'), 'models')
        require(bom.keys() == models.keys(), 'BOM/model instance mismatch')
        moving = set()
        for key, item in bom.items():
            require(type(item.get('driven')) is bool, key + ': declare driven')
            if item.get('driven') is True:
                moving.add(key)
        for key, item in models.items():
            for field in ('source', 'ports'):
                require(text(item.get(field)), key + ': missing ' + field)
            for field in ('model', 'validation'):
                file(item.get(field), key + ' ' + field)
        mechanisms = data.get('mechanisms')
        if require(isinstance(mechanisms, list), 'missing mechanism inventory'):
            paths = index(mechanisms, 'mechanisms') if mechanisms else {}
            require(paths.keys() == moving, 'driven part lacks mechanism or BOM mismatch')
            for key, part in paths.items():
                for kind in ('support', 'drive'):
                    path = part.get(kind)
                    require(isinstance(path, list) and len(path) >= 2 and path[-1] == key
                            and len(set(path)) == len(path) and set(path) <= bom.keys(),
                            key + ': invalid ' + kind + ' path')
                file(part.get('joints'), key + ' joints')

        interventions = set()
        for kind in TRIALS + (('transmission',) if moving else ()):
            trial = data['traces'].get(kind, {})
            for field in ('change', 'quantity', 'unit'):
                require(text(trial.get(field)), kind + ': missing ' + field)
            tol = trial.get('tolerance')
            valid = require(number(tol) and tol >= 0, kind + ': invalid tolerance')
            values, paths = [], set()
            for phase in ('baseline', 'intervention', 'restored'):
                label = kind + '/' + phase
                path = file(trial.get(phase), label)
                if not path:
                    continue
                paths.add(path)
                if phase == "intervention":
                    require(path not in interventions, kind + ": reused intervention")
                    interventions.add(path)
                run = read(path)
                require(run.get('elf_sha256') == digest and digest, label + ': image mismatch')
                require(run.get('quantity') == trial.get('quantity') and run.get('unit') == trial.get('unit'),
                        label + ': measurement mismatch')
                file(run.get('raw'), label + ' raw log')
                if phase != 'intervention':
                    times = [run.get('time_s', {}).get(s) for s in STEPS]
                    require(all(number(t) and t >= 0 for t in times) and times == sorted(times)
                            and times[-1] > times[0], label + ': missing or unordered closed loop')
                if require(number(run.get('value')), label + ': invalid value'):
                    values.append(run['value'])
            require(len(paths) == 3, kind + ': need three distinct trace files')
            if valid and len(values) == 3:
                base, broken, restored = values
                require(abs(broken - base) > tol, kind + ': no measured intervention effect')
                require(abs(restored - base) <= tol, kind + ': recovery out of tolerance')

    try:
        inspect()
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RuntimeError, OverflowError) as exc:
        errors.append('invalid R1 record: ' + str(exc))
    return ['R1/' + design + ': ' + message for message in errors]
