#!/usr/bin/env python3
"""Export individual proof sentences/equations and their exact Lean ranges alongside the statement annotations.

Project adapter for this exposition, using the existing PDF-marker geometry and
Literature Links format. It does not modify TauCeti or the generated runtimes.
Run from the repository root after building the canonical PDF and committing
informal/markers.json. See README.md for the complete sequence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
NS = 'org.mathlib-initiative.formal-companion.overlay'
CONFIG = 'informal/proofsteps.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


# The libraries other than TauCeti that a proof step may link to: the repository each is
# pinned from, the roots of its module names, and whether informal/declarations.json
# must list it at the same revision (it does for a library whose notions the text links).
PACKAGES = {
    'mathlib': {'url': 'https://github.com/leanprover-community/mathlib4',
                'modules': ('Mathlib',), 'inventory': True},
    'stacks': {'url': 'https://github.com/AxiomMath/Stacks',
               'modules': ('StacksCore', 'StacksFrontier'), 'inventory': False},
    'examples': {'url': 'https://github.com/Deicyde/cohen-examples',
                 'modules': ('CohenExamples',), 'inventory': False},
}


def target_library(config, target):
    """The target's explicitly pinned dependency, or the exposition's own library."""
    package = target.get('package')
    if package is None:
        return config['library']
    if package not in PACKAGES:
        raise ValueError('unsupported proof-step package')
    pin = config.get('dependencies', {}).get(package, {})
    if (pin.get('url') != PACKAGES[package]['url']
            or not re.fullmatch(r'[0-9a-f]{40}', pin.get('commit', ''))):
        raise ValueError('proof-step dependency needs its pinned repository and commit')
    return pin


def read_targets(config, library, packages=None):
    """Refuse stale ranges before generating or replacing any annotation."""
    if config.get('schema') != 'cohen-structure-theorem/proof-steps' or config.get('schema_version') != 2:
        raise ValueError('unsupported proofsteps.json schema')
    if not re.fullmatch(r'[0-9a-f]{40}', config.get('library', {}).get('commit', '')):
        raise ValueError('proof steps need a pinned library commit')
    result = {}
    for step in config['steps']:
        sid = step['id']
        if not re.fullmatch(r'[1-9][0-9]*\.[1-9][0-9]*-[a-z][a-z0-9-]*', sid) or sid in result:
            raise ValueError(f'invalid or repeated proof-step id: {sid}')
        if step.get('span') not in ('inline', 'display'):
            raise ValueError(f'{sid}: proof step must mark a sentence or equation')
        guide = step.get('proof')
        if guide and (guide.get('kind') not in ('direct', 'helper', 'chain')
                      or not isinstance(guide.get('summary', ''), str)):
            raise ValueError(f'{sid}: invalid proof correspondence')
        if len(step['targets']) > 1 and (not guide or guide['kind'] != 'chain'):
            raise ValueError(f'{sid}: multiple targets require an explicit helper chain')
        if guide and guide['kind'] == 'chain' and len(step['targets']) < 2:
            raise ValueError(f'{sid}: a helper chain needs at least two targets')
        if not step['targets']:
            raise ValueError(f'{sid}: no Lean target')
        if len({t['role'] for t in step['targets']}) != 1:
            raise ValueError(f'{sid}: a chain must use one relation for its targets')
        targets = []
        seen = set()
        for target in step['targets']:
            module = target['module']
            pin = target_library(config, target)
            package = target.get('package')
            roots = PACKAGES[package]['modules'] if package else ('TauCeti',)
            if not re.fullmatch('(?:' + '|'.join(roots) + r')(?:\.[A-Za-z_][A-Za-z0-9_]*)+', module):
                raise ValueError(f'{sid}: invalid module')
            relative = module.replace('.', '/') + '.lean'
            source = library
            if package:
                if packages is None:
                    raise ValueError(f'{sid}: dependency range requires --packages-src')
                source = packages / package
                head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
                if head != pin['commit']:
                    raise ValueError(f'{sid}: dependency checkout is not at its pinned revision')
                pinned = subprocess.check_output(['git', '-C', str(source), 'show', pin['commit'] + ':' + relative])
                if (source / relative).read_bytes() != pinned:
                    raise ValueError(f'{sid}: dependency source differs from its pinned revision')
            bounds = target['lines']
            raw = (source / relative).read_bytes().splitlines(keepends=True)
            if len(bounds) != 2 or any(type(n) is not int for n in bounds) or not 1 <= bounds[0] <= bounds[1] <= len(raw):
                raise ValueError(f'{sid}: invalid Lean range')
            code = b''.join(raw[bounds[0] - 1:bounds[1]])
            if digest(code) != target['sha256']:
                raise ValueError(f'{sid}: Lean range changed in {module}:{bounds}')
            if target['role'] not in ('key', 'support'):
                raise ValueError(f'{sid}: unsupported target role')
            key = (package, module, *bounds)
            if key in seen:
                raise ValueError(f'{sid}: duplicate Lean range')
            seen.add(key)
            if target.get('context'):
                validate_context(target, raw, sid)
            targets.append((target, code.decode('utf-8').rstrip('\n')))
        result[sid] = targets
    return result


RESULT_KINDS = ('definition', 'lemma', 'proposition', 'theorem', 'corollary', 'example')


def mathlib_results(config, item_ids):
    """The numbered results that are not exported statements of TauCeti: `{id: kind}`.

    items.json holds only declarations that TauCeti exports, so these are listed beside
    the steps that link them. A result with `"links": "mathlib"` is one that Mathlib
    proves: it has a linked step, and all its steps point into Mathlib. A result with
    `"links": "stacks"` is a statement of the Stacks project that the formalization of
    the Stacks project by Axiom Math states: it has a step that points into that
    library, and each of its other steps points into that library or, for a part that
    TauCeti proves, into TauCeti. A result with `"links": "examples"` is an example that
    the project's own repository of examples proves: it has a step that points into that
    repository, and each of its other steps points into that repository or, for a part
    that Mathlib or TauCeti states, into that library. A result with `"links": "library"`
    is a lemma that TauCeti proves in a private declaration: it has a linked step, and its
    first step, its statement, points into TauCeti. A result with `"links": "none"` is the
    text's own, a definition, an example or a result that no linked library states, and it
    owns no step. Every step belongs to an item or to a result.
    """
    results, linked = {}, {}
    for row in config.get('results', []):
        rid = row.get('id')
        if not isinstance(rid, str) or not re.fullmatch(r'[1-9][0-9]*\.[1-9][0-9]*', rid) or rid in results:
            raise ValueError(f'invalid or repeated result: {rid}')
        if rid in item_ids:
            raise ValueError(f'{rid}: a result cannot also be an item of items.json')
        if row.get('kind') not in RESULT_KINDS or not row.get('title'):
            raise ValueError(f'{rid}: a result needs a kind and a title')
        if row.get('links') not in (*PACKAGES, 'library', 'none'):
            raise ValueError(f'{rid}: a result links to mathlib, to stacks, to examples, to library '
                             'or to none')
        results[rid] = row['kind']
        if row['links'] != 'none':
            linked[rid] = row['links']
    used, in_stacks, in_examples = set(), set(), set()
    for step in config['steps']:
        item = step['item']
        if not step['id'].startswith(item + '-'):
            raise ValueError(f'{step["id"]}: step belongs to another item')
        if item in linked:
            packages = {target.get('package') for target in step['targets']}
            if linked[item] == 'mathlib' and packages != {'mathlib'}:
                raise ValueError(f'{step["id"]}: a Mathlib result must link to Mathlib')
            if linked[item] == 'stacks' and packages not in ({'stacks'}, {None}):
                raise ValueError(f'{step["id"]}: a step of a Stacks result links to the Stacks '
                                 'formalization or to the library')
            if packages == {'stacks'}:
                in_stacks.add(item)
            if linked[item] == 'examples' and packages not in ({'examples'}, {'mathlib'}, {None}):
                raise ValueError(f'{step["id"]}: a step of an example links to the examples '
                                 'repository, to Mathlib or to the library')
            if packages == {'examples'}:
                in_examples.add(item)
            if linked[item] == 'library' and item not in used and packages != {None}:
                raise ValueError(f'{step["id"]}: the statement of a library result must link to the library')
            used.add(item)
        elif item in results:
            raise ValueError(f'{step["id"]}: a result that links to none cannot own a step')
        elif item not in item_ids:
            raise ValueError(f'{step["id"]}: step refers to an unknown item')
    if used != set(linked):
        raise ValueError('a result that links to Lean has no linked step')
    for rid, links in linked.items():
        if links == 'stacks' and rid not in in_stacks:
            raise ValueError(f'{rid}: a Stacks result needs a step in the Stacks formalization')
        if links == 'examples' and rid not in in_examples:
            raise ValueError(f'{rid}: an example needs a step in the examples repository')
    return results


def validate_context(target, raw, sid):
    """Bind the explanation to a named enclosing declaration at the pinned source."""
    context = target['context']
    bounds = context.get('lines', [])
    if (len(bounds) != 2 or any(type(n) is not int for n in bounds)
            or not 1 <= bounds[0] <= target['lines'][0] <= target['lines'][1] <= bounds[1] <= len(raw)):
        raise ValueError(f'{sid}: context does not enclose the selected range')
    source = b''.join(raw[bounds[0]-1:bounds[1]])
    if digest(source) != context.get('sha256'):
        raise ValueError(f'{sid}: enclosing declaration changed')
    declaration = re.compile(r'(?:(?:public|private|noncomputable|protected|unsafe) )*'
                             r'(?:theorem|lemma|def|abbrev|instance|structure|class)(?: \(priority := \w+\))?(?: ([^\s:{(\[]+))?(?=[\s:{(\[]|$)')
    match = declaration.match(raw[bounds[0]-1].decode())
    if not match or not names_declaration(context.get('declaration'), match[1]):
        raise ValueError(f'{sid}: wrong enclosing declaration name')
    if any(declaration.match(line.decode()) for line in raw[bounds[0]:bounds[1]]):
        raise ValueError(f'{sid}: context crosses into another declaration')
    if not isinstance(context.get('conclusion'), str) or not context['conclusion'].strip():
        raise ValueError(f'{sid}: context needs a mathematical conclusion')
    if 'explanation' in context and not isinstance(context['explanation'], str):
        raise ValueError(f'{sid}: optional explanation must be text')
    for row in context.get('notation', []):
        if not all(isinstance(row.get(k), str) and row[k].strip() for k in ('math', 'lean')):
            raise ValueError(f'{sid}: invalid notation correspondence')


def names_declaration(full, written):
    """Whether a qualified name is the one written in the source.

    The source gives the name relative to its open namespaces. It gives none
    for an anonymous instance, whose generated name starts with `inst`.
    """
    if not isinstance(full, str) or not full:
        return False
    if written is None:
        return full.split('.')[-1].startswith('inst')
    written = written.removeprefix('_root_.')
    return full == written or full.endswith('.' + written)


def exported_context(target):
    return {k: v for k, v in target.get('context', {}).items() if k != 'sha256'}


def equation_box(geo, start, end, dimensions, pad, sp_per_bp):
    """Bound just the measured math box, never the surrounding paragraph."""
    width, height, depth = [int(n) / sp_per_bp for n in dimensions]
    if start['abspage'] != end['abspage'] or abs(start['posy'] - end['posy']) > 2:
        raise ValueError('equation markers must share one baseline and page')
    left = start['posx'] / sp_per_bp
    if abs((end['posx'] - start['posx']) / sp_per_bp - width) > .02:
        raise ValueError('equation width differs from its measured math box')
    baseline = geo.from_top(start)
    return [start['abspage'], left-pad, baseline-height-pad,
            width+2*pad, height+depth+2*pad]


ACCENT_BP = 3.5       # ink thinner than this is not a line of text
ACCENT_GAP_BP = 2.0   # an accent is at most this far above the line it belongs to


def join_accents(page):
    """Count as ink the blank rows between a line of text and the accents over it.

    The marker tool reads every run of ink rows as one line. A tilde over a capital letter
    can lie above everything else on its line, with blank rows below it. Read as a line of
    its own, it carries the highlight of a sentence that begins or ends on that line to the
    margin, across the sentence beside it. A thin run that is nearer to the line above
    belongs to that line (the foot of a subscript, say) and is left alone.
    """
    runs, start = [], None
    for r in range(page.h + 1):
        inked = r < page.h and page.rows[r] is not None
        if inked and start is None:
            start = r
        elif not inked and start is not None:
            runs.append((start, r - 1))
            start = None
    for n in range(len(runs) - 1):
        (top, bottom), below = runs[n], runs[n + 1][0]
        gap = below - bottom - 1
        if bottom - top + 1 > ACCENT_BP * page.sy or gap > ACCENT_GAP_BP * page.sy:
            continue
        if n and top - runs[n - 1][1] - 1 <= gap:
            continue
        for r in range(bottom + 1, below):
            page.rows[r] = page.rows[bottom]


def proof_boxes(build, config, fc, markers):
    aux = fc.read_aux(build.aux)
    raw = build.aux.read_text()
    actual, dimensions, results = [], {}, []
    for command, count in [('step', 3), ('math', 4), ('result', 4)]:
        for match in re.finditer(r'\\cst@aux'+command+r'(?![A-Za-z@])', raw):
            groups = fc._groups(raw, match.end(), count)
            if groups is None:
                raise ValueError('malformed proof-step marker')
            values = groups[0]
            if command == 'step':
                actual.append(tuple(values))
            elif command == 'result':
                results.append(tuple(values))
            else:
                if values[0] in dimensions:
                    raise ValueError('duplicate equation dimensions')
                dimensions[values[0]] = values[1:]
    expected = [(s['id'], s['span'], s['title']) for s in config['steps']]
    if actual != expected:
        raise ValueError('sentence/equation markers do not match proofsteps.json in order and title')
    if results != [(r['id'], r['kind'], r['title'], r['links']) for r in config.get('results', [])]:
        raise ValueError('numbered results do not match proofsteps.json in order, kind, title and links')
    if set(dimensions) != {s['id'] for s in config['steps'] if s['span']=='display'}:
        raise ValueError('equation dimensions do not match the marked equations')
    geo = markers.Geometry(aux.geometry, fc.pdf_pages(build.pdf))
    params = markers.Params.of(build.config.boxes)
    ink = markers.render_pages(build.pdf, geo, params)
    for page in ink:
        join_accents(page)
    rows = []
    for step in config['steps']:
        name = 'fc:proof:' + step['id']
        start, end = aux.positions[name + ':start'], aux.positions[name + ':end']
        if step['span'] == 'inline':
            spans = markers.notion_spans(geo, ink, params, start, end, step['id'])
            boxes = [s.box() for s in spans]
        else:
            boxes = [equation_box(geo, start, end, dimensions[step['id']], params.pad_bp, fc.SP_PER_BP)]
        rows.append({'id': step['id'], 'title': step['title'], 'span': step['span'],
                     'boxes': markers.to_fractions(geo, boxes)})
    return rows


def pdf_subjects(step, boxes):
    """One region per page, with one quadrilateral for every marked line.

    Reusing a region id on separate endpoints discards later endpoints in the
    viewer. Keep the line shapes together in that region's quads instead.
    """
    by_page = {}
    for page, x, y, width, height in boxes:
        by_page.setdefault(page, []).append((x, y, round(x+width, 6), round(y+height, 6)))
    subjects = []
    for page, lines in by_page.items():
        left, top = min(b[0] for b in lines), min(b[1] for b in lines)
        right, bottom = max(b[2] for b in lines), max(b[3] for b in lines)
        quads = [[x,y,right,y,right,bottom,x,bottom] for x,y,right,bottom in lines]
        subjects.append({'location': {'page': page, 'rect': [left,top,round(right-left,6),round(bottom-top,6)]},
            'title': step['title'], 'extensions': {NS: {
                'region': f'proof-{step["id"]}@p{page:03d}', 'quads': quads}}})
    return subjects


def notion_excerpt(text, name, lean):
    """A dependency declaration's `(line, excerpt)`, found by its full name.

    The producer's index closes one block for each `end`, so it loses the names after
    an `end A.B` that closes two nested namespaces, as in Mathlib's
    RingTheory/Smooth/Basic.lean. Here `end A.B` closes every namespace it names.
    """
    lines = text.split('\n')
    code = lean.code_line_starts(lines)
    blocks, found = [], []
    for i, line in enumerate(lines):
        if not code[i]:
            continue
        if match := lean.NAMESPACE_RE.match(line):
            blocks.append((True, match[1].split('.')))
        elif match := lean.SECTION_RE.match(line):
            blocks.append((False, match[2].strip().split('.') if match[2] else []))
        elif lean.MUTUAL_RE.match(line):
            blocks.append((False, []))
        elif match := lean.END_RE.match(line):
            wanted, closed = len(match[1].strip().split('.')) if match[1] else 0, 0
            while blocks:
                closed += len(blocks.pop()[1])
                if closed >= wanted:
                    break
        elif match := lean.DECL_RE.match(line):
            space = [part for is_namespace, parts in blocks if is_namespace for part in parts]
            written = match['name']
            full = (written.removeprefix('_root_.') if written.startswith('_root_.')
                    else '.'.join([*space, written]))
            if full == name:
                found.append((i, match['kw'].split()[0]))
    if len(found) != 1:
        raise ValueError(f'{name}: {len(found)} declarations of this name in the pinned source')
    i, keyword = found[0]
    if keyword in lean.DEFINITION_KEYWORDS:
        return i + 1, lean.definition_text(lines, i, code)
    return i + 1, lean.statement_text(lines, i, lean.declaration_end(lines, i, code))


def complete_notions(declarations, packages, lean, dumps):
    """Give every dependency notion its excerpt and its source line."""
    references = {row['name']: row for row in declarations['references']}
    for path in sorted((ROOT / 'annotations').rglob('notion-*.json')):
        record = json.loads(path.read_text())
        changed = False
        for end in record['object']:
            ext = end['extensions'][NS]
            row = references.get(ext['declaration']['id'])
            if ext.get('snippet') or row is None or packages is None:
                continue
            source = row['module'].replace('.', '/') + '.lean'
            line, text = notion_excerpt((packages / row['package'] / source).read_text(), row['name'], lean)
            ext['snippet'] = {'line': line, 'text': text}
            ext['destination'] |= {'href': f"https://{row['repo']}/blob/{row['commit']}/{source}",
                                   'fragment': f'L{line}'}
            changed = True
        if changed:
            path.write_bytes(dumps(record))


def check_notions(bundle):
    """Every notion card shows the Lean it names."""
    count = 0
    for row in bundle['annotations']:
        if not row['annotation']['id'].startswith('notion:'):
            continue
        for end in row['annotation']['object']:
            ext = end['extensions'][NS]
            if not ext.get('snippet', {}).get('text') or '/blob/' not in ext['destination']['href']:
                raise ValueError(f"{row['annotation']['id']}: no Lean excerpt")
            count += 1
    print(f'PASS {count} notion excerpts')


def check_export(root=ROOT):
    config = json.loads((root / CONFIG).read_text())
    items = json.loads((root / 'informal/items.json').read_text())['items']
    mathlib_results(config, {item['id'] for item in items})
    bundle = json.loads((root / 'pdf-overlay/annotations.bundle.json').read_text())
    rows = [r['annotation'] for r in bundle['annotations'] if r['annotation'].get('kind') == 'proof_step']
    expected = {}
    for step in config['steps']:
        for n, target in enumerate(step['targets'], 1):
            expected[(f'proof-{step["id"]}', f'proof-{step["id"]}-{n}')] = target
    seen = set()
    for row in rows:
        for end in row['object']:
            ext = end['extensions'][NS]
            key = (row['id'], ext['declaration']['id'])
            if key not in expected or key in seen:
                raise ValueError(f'unexpected or repeated proof-step target: {key}')
            seen.add(key)
            target = expected[key]
            if ext.get('proof_context', {}) != exported_context(target):
                raise ValueError(f'{key}: exported proof context differs from its curation')
            step = next(s for s in config['steps'] if 'proof-' + s['id'] == row['id'])
            if row['extensions'][NS].get('proof') != step.get('proof'):
                raise ValueError(f'{key}: exported proof correspondence differs from its curation')
            location = {'module': target['module'], 'lines': target['lines']}
            if target.get('declaration'):
                location['declaration'] = target['declaration']
            pin = target_library(config, target)
            if end['location'] != location or end['version'] != pin['commit'] or end['uri'] != pin['url']:
                raise ValueError(f'{key}: wrong Lean source location')
            code = ext['snippet']['text']
            if digest((code+'\n').encode()) != target['sha256'] or ext['snippet']['line'] != target['lines'][0]:
                raise ValueError(f'{key}: exported snippet differs from the pinned range')
            first, last = target['lines']
            href = pin['url']+'/blob/'+pin['commit']+'/'+target['module'].replace('.', '/')+'.lean'
            if ext['destination']['href'] != href or ext['destination']['fragment'] != f'L{first}-L{last}':
                raise ValueError(f'{key}: destination does not select the full range')
            if row['relation'] != ('relatedMatch' if target['role']=='support' else 'closeMatch'):
                raise ValueError(f'{key}: wrong proof-step relation')
            pages = set()
            for subject in row['subject']:
                location = subject['location']
                page, rect = location['page'], location['rect']
                if page in pages:
                    raise ValueError(f'{key}: repeated region on a page loses sentence lines')
                pages.add(page)
                if len(rect)!=4 or any(x < 0 for x in rect) or rect[2] <= 0 or rect[3] <= 0 or rect[0]+rect[2]>1 or rect[1]+rect[3]>1:
                    raise ValueError(f'{key}: invalid PDF box')
                quads = subject['extensions'][NS].get('quads', [])
                if not quads or any(len(q)!=8 or any(not 0<=x<=1 for x in q) for q in quads):
                    raise ValueError(f'{key}: missing or malformed sentence quadrilaterals')
                x,y,w,h = rect
                if any(not (x-1e-6 <= q[i] <= x+w+1e-6 and y-1e-6 <= q[i+1] <= y+h+1e-6)
                       for q in quads for i in (0,2,4,6)):
                    raise ValueError(f'{key}: sentence quadrilateral outside its region')
    if seen != set(expected):
        raise ValueError('missing proof-step targets')
    print(f'PASS {len(config["steps"])} sentence/equation steps, {len(seen)} pinned Lean ranges')
    check_notions(bundle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='check exported snippets and ranges offline')
    parser.add_argument('--formal-companion', type=Path)
    parser.add_argument('--library-src', type=Path)
    parser.add_argument('--packages-src', type=Path)
    parser.add_argument('--build-dir', type=Path)
    parser.add_argument('--pdf-url')
    args = parser.parse_args()
    if args.check:
        check_export()
        return
    if not all([args.formal_companion, args.library_src, args.build_dir, args.pdf_url]):
        parser.error('export requires --formal-companion, --library-src, --build-dir and --pdf-url')
    config = json.loads((ROOT / CONFIG).read_text())
    declarations = json.loads((ROOT / 'informal/declarations.json').read_text())
    for package, pin in config.get('dependencies', {}).items():
        if package not in PACKAGES:
            raise ValueError('unsupported proof-step package')
        known = {(r.get('repo'), r.get('commit')) for r in declarations['references']
                 if r.get('package') == package}
        # A library with no notion in the inventory is pinned by read_targets alone, which
        # compares each linked file with the checkout at the pinned revision.
        if ((known or PACKAGES[package]['inventory'])
                and (pin['url'].removeprefix('https://'), pin['commit']) not in known):
            raise ValueError('proof-step dependency differs from the pinned source inventory')
    targets = read_targets(config, args.library_src, args.packages_src)
    item_table = json.loads((ROOT / 'informal/items.json').read_text())['items']
    results = mathlib_results(config, {item['id'] for item in item_table})
    informal = json.loads((ROOT / 'informal/informalize.json').read_text())
    if config['library']['commit'] != informal['library']['commit']:
        raise ValueError('proof-step library differs from the exposition')
    # Both imports are the already vendored runtime; nothing is written into it.
    sys.path.insert(0, str(ROOT / 'informal/tools'))
    import fccommon as fc
    import extract_markers as markers
    build = fc.Build(args.build_dir)
    for path in (ROOT / 'informal').rglob('*'):
        if path.is_file() and path.name != 'markers.json':
            built = build.src / path.relative_to(ROOT / 'informal')
            if not built.is_file() or built.read_bytes() != path.read_bytes():
                raise ValueError(f'PDF was not built from current {path.relative_to(ROOT)}')
    boxes = proof_boxes(build, config, fc, markers)
    sys.path.insert(0, str(args.formal_companion / 'scripts'))
    from overlay import export as base_export, sync, defaults
    head = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
    extra = ['--pdf', str(build.pdf), '--pdf-url', args.pdf_url,
             '--library-src', str(args.library_src), '--source-title', json.loads((ROOT / 'pdf-overlay/overlay.config.json').read_text())['title']]
    if args.packages_src:
        extra += ['--packages-src', str(args.packages_src)]
    # Export the committed source from a clean snapshot: the previous generated
    # annotations in ROOT may legitimately be dirty while regenerating them.
    with tempfile.TemporaryDirectory(prefix='cohen-proof-export-') as tmp:
        snapshot = Path(tmp) / 'source'
        subprocess.run(['git', '-C', str(ROOT), 'worktree', 'add', '--detach', str(snapshot), head],
                       check=True, capture_output=True)
        try:
            def runner(argv):
                argv = list(argv)
                argv[2] = str(snapshot)
                return subprocess.run([sys.executable, str(args.formal_companion / 'scripts/cf.py'), *argv],
                                      text=True, capture_output=True)
            base_export.export(ROOT, convention='informal-markers', commit=head, extra=extra, runner=runner)
        finally:
            subprocess.run(['git', '-C', str(ROOT), 'worktree', 'remove', str(snapshot)],
                           check=True, capture_output=True)
    from adapters import leansnippets
    complete_notions(declarations, args.packages_src, leansnippets, defaults.dumps)
    manifest = json.loads((ROOT / 'pdf-overlay/GENERATED.json').read_text())['annotations']
    # Preserve the existing statement records; place steps beside an unambiguous owner.
    owner_items = {step['item'] for step in config['steps']}
    owner_kinds = {item['id']: item['kind'] for item in item_table
                   if item['id'] in owner_items and not item['parts']}
    owner_kinds |= {rid: kind for rid, kind in results.items() if rid in owner_items}
    for item, kind in owner_kinds.items():
        section = item.split('.')[0]
        aid = kind + '-' + item
        directory = ROOT / 'annotations' / section / aid
        directory.mkdir(parents=True, exist_ok=True)
        for path in list((ROOT / 'annotations' / section).glob('*.json')):
            if json.loads(path.read_text()).get('id') == aid:
                path.replace(directory / path.name)
    for step, region in zip(config['steps'], boxes):
        section = step['item'].split('.')[0]
        kind = owner_kinds.get(step['item'])
        dirname = kind + '-' + step['item'] if kind else 'proof-' + step['id']
        directory = ROOT / 'annotations' / section / dirname
        directory.mkdir(exist_ok=True)
        objects = []
        for n, (target, code) in enumerate(targets[step['id']], 1):
            iid = 'proof-' + step['id']
            subjects = pdf_subjects(step, region['boxes'])
            loc = {'module': target['module'], 'lines': target['lines']}
            if target.get('declaration'):
                loc['declaration'] = target['declaration']
            start, end = target['lines']
            # Dependency cards can make the folder defaults name another library.
            # Each proof range must explicitly retain its own pinned source.
            pin = target_library(config, target)
            obj = {'type': 'lean', 'uri': pin['url'],
                'version': pin['commit'],
                'location': loc, 'title': target['title'], 'role': target['role'],
                'extensions': {NS: {
                    'declaration': {'id': f'{iid}-{n}', 'kind': 'proof_step'},
                    'destination': {'href': pin['url'] + '/blob/' + pin['commit'] + '/' + target['module'].replace('.', '/') + '.lean',
                                    'fragment': f'L{start}-L{end}', 'resolution': 'exact'},
                    'snippet': {'line': start, 'text': code}}}}
            if target.get('context'):
                obj['extensions'][NS]['proof_context'] = exported_context(target)
            objects.append(obj)
        record = {'id': iid, 'kind': 'proof_step',
            'relation': 'relatedMatch' if target['role'] == 'support' else 'closeMatch',
            'subject': subjects, 'object': objects,
            'extensions': {NS: {'provenance': {'actor': 'agent', 'method': 'agent_annotation',
                'confirmed_by_human': False}, 'locator': {'physical': sorted({b[0] for b in region['boxes']}),
                                                        'printed': sorted({b[0] for b in region['boxes']})}}}}
        if step.get('proof'):
            record['extensions'][NS]['proof'] = step['proof']
        elif ' '.join(target['title'].split()) != ' '.join(step['title'].split()):
            record['note'] = target['title']
        (directory / f'proof-{step["id"]}-01.json').write_bytes(defaults.dumps(record))
    found = sync.read_annotations(ROOT)
    if found.problems:
        raise ValueError('; '.join(found.problems))
    manifest['count'] = sync.annotation_count(found.files)
    manifest['manifest_sha256'] = sync.manifest_sha256(found.files)
    inputs = {row['path']: row for row in manifest['inputs']}
    source_paths = list((ROOT / 'informal').rglob('*.tex')) + list((ROOT / 'informal').glob('*.sty'))
    for rel in [CONFIG, 'tools/proof_steps.py', 'tools/mathlib_hovers.py', 'tools/package_hovers.py',
                *[p.relative_to(ROOT).as_posix() for p in source_paths]]:
        inputs[rel] = {'path': rel, 'sha256': digest((ROOT / rel).read_bytes())}
    # A curation input that was renamed or removed is no longer an input.
    manifest['inputs'] = [inputs[k] for k in sorted(inputs) if (ROOT / k).is_file()]
    sync.record_annotations(ROOT, manifest)
    sync.sync(ROOT)
    pdf = json.loads((ROOT / 'pdf-overlay/overlay.config.json').read_text())['pdf']
    cache = ROOT / pdf['cache_dir']
    cache.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(build.pdf, cache / pdf['file_name'])
    report = {'pdf_sha256': digest(build.pdf.read_bytes()), 'library': config['library'],
              'proof_steps': len(boxes), 'lean_ranges': sum(map(len, targets.values())),
              'annotations': manifest['count'], 'steps': boxes, 'confirmed_by_human': False}
    (args.build_dir / 'proof-steps-report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='steps'}, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        raise SystemExit(str(error)) from error
