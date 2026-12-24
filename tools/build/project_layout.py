"""Resolve canonical source paths and stage disposable Godot project inputs."""
from pathlib import Path, PurePosixPath
import re
import shutil


# These canonical repository layers have explicit staging owners. Allowing a
# copy under game/ would attach host, test, or publication inputs to a package.
_RESERVED_GAME_ROOTS = ('.github', 'docs', 'platform', 'tests', 'tools', 'web')


PRODUCTION_FILES = frozenset({
    "project.godot", "main.tscn", "export_presets.cfg",
    "cafe_planes.bin", "steam.bin", "terrain.bin", "traffic.bin",
})


def game_root(repository):
    repository = Path(repository)
    return repository / 'game' if (repository / 'game/project.godot').is_file() else repository


def source_path(repository, resource):
    """Resource labels stay stable; historical source checkouts keep old paths."""
    path = PurePosixPath(resource)
    if path.is_absolute() or '..' in path.parts or '\\' in resource:
        raise ValueError('Unsafe source resource path')
    repository = Path(repository)
    if path.parts[:1] == ('tools',) and len(path.parts) == 3:
        candidates = (repository / resource, repository / 'tools' / path.name)
        matches = [candidate for candidate in candidates if candidate.is_file()]
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous source tool: ' + resource)
        return matches[0]
    if game_root(repository) != repository:
        if path.parts[0] in {'web', 'firebase'}:
            return repository / 'platform' / resource
        if path.parts[0] in {'scripts', 'assets', 'data', 'shaders'} or resource in PRODUCTION_FILES:
            return repository / 'game' / resource
    return repository / resource


def resource_name(repository_path):
    """Convert a tracked production path into its project-local export label."""
    path = PurePosixPath(repository_path)
    if path.parts[:1] == ('game',):
        return str(PurePosixPath(*path.parts[1:]))
    if path.parts[:2] == ('platform', 'web'):
        return str(PurePosixPath(*path.parts[1:]))
    return repository_path


_SHARED_MODULES = ('inbox', 'save_log', 'vault')
_SHELL_MODULES = {
    'little_leaf_shell.html': (*_SHARED_MODULES, 'preferences'),
    'little_leaf_crazygames_shell.html': (*_SHARED_MODULES, 'crazygames'),
}


def render_shell(path):
    """Inline only the named, ordered modules from this template's own directory."""
    template = path.read_bytes()
    names = [f'little_leaf_{name}.js' for name in _SHELL_MODULES[path.name]]
    markers = [f'/* @inline {name} */'.encode() for name in names]
    if re.findall(rb'/\* @inline .*? \*/', template) != markers:
        raise ValueError('Missing, duplicated or reordered shell scripts in ' + path.name)
    for name, marker in zip(names, markers):
        module = path.with_name(name)
        if module.is_symlink():
            raise ValueError('Symlink shell module: ' + name)
        source = module.read_bytes().strip()
        if not source or b'</script' in source.lower() or b'/* @inline ' in source or source in template:
            raise ValueError('Unsafe, empty or duplicated shell module: ' + name)
        template = template.replace(marker, source)
    return template


def projected_shells(repository):
    """Keep source hashes for templates and JS, and bind the staged HTML separately."""
    web = Path(repository) / 'platform/web'
    # Old flat projects and non-Web test fixtures do not have these templates.
    if not any((web / name).is_file() for name in _SHELL_MODULES):
        return {}
    return {'web/' + name: render_shell(web / name) for name in _SHELL_MODULES}


def stage_project(repository, destination, *, tests=False, ignore=None):
    """One canonical production tree; overlays exist only in disposable copies."""
    repository, destination = Path(repository), Path(destination)
    root = game_root(repository)
    if root != repository:
        # Inspect directory entries without following them. A dangling Windows
        # junction can report both exists() and is_symlink() as false.
        conflicts = sorted(entry.name for entry in root.iterdir()
                           if entry.name.casefold() in _RESERVED_GAME_ROOTS)
        if conflicts:
            paths = ', '.join(f'game/{name}' for name in conflicts)
            raise ValueError(f'Repository layers must remain outside game/: {paths}')
    shutil.copytree(root, destination, ignore=ignore)
    if root != repository:
        shutil.copytree(repository / 'platform/web', destination / 'web', ignore=ignore)
        for name, data in projected_shells(repository).items():
            (destination / name).write_bytes(data)
        if tests:
            shutil.copytree(repository / 'tests', destination / 'tests', ignore=ignore)
            shutil.copytree(repository / 'docs/testing', destination / 'docs/testing', ignore=ignore)
            _stage_historical_fixture_paths(destination)


def _stage_historical_fixture_paths(destination):
    """Adapt shared old-reader preloads in disposable current-source copies."""
    destination = Path(destination)

    def resource(match):
        name = match.group(1).decode('utf-8')
        if (destination / 'scripts' / name).is_file():
            return match.group(0)
        paths = sorted((destination / 'scripts').glob('*/' + name))
        if len(paths) != 1:
            raise ValueError('Historical fixture requires one current script: ' + name)
        return ('res://' + paths[0].relative_to(destination).as_posix()).encode('utf-8')
    for label in (
            'tests/fixtures/before_dishwashing_main.gd',
            'tests/queue_backward_fixture.gd',
            'tests/fixtures/queue_backward_fixture.gd',
            'tests/test_shell_segment_contract.gd',
            'tests/fixtures/test_shell_segment_contract.gd'):
        fixture = destination / label
        if not fixture.is_file():
            continue
        original = fixture.read_bytes()
        adapted = re.sub(rb'res://scripts/([^/"\s]+\.gd)', resource, original)
        if label == 'tests/fixtures/before_dishwashing_main.gd':
            # Keep the frozen controller intact on disk. Only adapt calls to
            # shared APIs retired since its pre-dishwashing snapshot.
            adapted = adapted.replace(
                b'SaveProfiles.first_existing(SaveProfiles.progress_candidates(SAVE_FILE))',
                b'SaveProfiles.progress_path()')
            adapted = adapted.replace(b'SettingsControls.new(self,SAVE_FILE)', b'SettingsControls.new(self)')
            for target in (b'target', b'target_item'):
                adapted = adapted.replace(
                    b'Model.cooking_seconds(Model.stove_speed_multiplier(' + target + b'))',
                    b'Model.BASE_COOK_SECONDS')
        if adapted != original:
            fixture.write_bytes(adapted)


if __name__ == '__main__':
    import sys
    sys.stdout.buffer.write(render_shell(Path(sys.argv[1])))
