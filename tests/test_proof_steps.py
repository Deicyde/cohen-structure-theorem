import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import unittest

spec = importlib.util.spec_from_file_location('proof_steps', Path(__file__).resolve().parents[1] / 'tools' / 'proof_steps.py')
proof_steps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof_steps)


class RangeValidation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'TauCeti/Example.lean'
        self.source.parent.mkdir()
        self.source.write_text('theorem sample : True := by\n  trivial\n')
        self.config = {'schema':'cohen-structure-theorem/proof-steps', 'schema_version':2,
            'library': {'commit':'a'*40}, 'steps':[{'id':'1.1-test', 'span':'inline', 'targets':[
                {'module':'TauCeti.Example', 'lines':[2,2],
                 'sha256':hashlib.sha256(b'  trivial\n').hexdigest(), 'role':'key'}]}]}

    def check(self):
        return proof_steps.read_targets(self.config, self.root)

    def test_valid_range_preserves_indentation(self):
        self.assertEqual(self.check()['1.1-test'][0][1], '  trivial')

    def test_source_edit_is_rejected(self):
        self.source.write_text('theorem sample : True := by\n  exact True.intro\n')
        with self.assertRaisesRegex(ValueError, 'range changed'):
            self.check()

    def test_out_of_file_range_is_rejected(self):
        self.config['steps'][0]['targets'][0]['lines']=[2,3]
        with self.assertRaisesRegex(ValueError, 'invalid Lean range'):
            self.check()

    def test_reversed_range_is_rejected(self):
        self.config['steps'][0]['targets'][0]['lines']=[2,1]
        with self.assertRaisesRegex(ValueError, 'invalid Lean range'):
            self.check()

    def test_duplicate_id_is_rejected(self):
        self.config['steps'].append(copy.deepcopy(self.config['steps'][0]))
        with self.assertRaisesRegex(ValueError, 'repeated'):
            self.check()

    def test_moving_branch_is_rejected(self):
        self.config['library']['commit']='main'
        with self.assertRaisesRegex(ValueError, 'pinned'):
            self.check()

    def test_module_cannot_escape_source_tree(self):
        self.config['steps'][0]['targets'][0]['module']='TauCeti...Example'
        with self.assertRaisesRegex(ValueError, 'invalid module'):
            self.check()

    def test_empty_targets_are_rejected(self):
        self.config['steps'][0]['targets']=[]
        with self.assertRaisesRegex(ValueError, 'no Lean target'):
            self.check()

    def test_unknown_role_is_rejected(self):
        self.config['steps'][0]['targets'][0]['role']='proof'
        with self.assertRaisesRegex(ValueError, 'target role'):
            self.check()

    def test_whole_proof_region_is_rejected(self):
        self.config['steps'][0]['span']='proof'
        with self.assertRaisesRegex(ValueError, 'sentence or equation'):
            self.check()

    def test_multiple_targets_need_an_explicit_chain(self):
        step=self.config['steps'][0]
        step['targets'].append(copy.deepcopy(step['targets'][0]))
        with self.assertRaisesRegex(ValueError, 'explicit helper chain'):
            self.check()

    def test_chain_order_and_duplicate_ranges(self):
        step=self.config['steps'][0]
        step['proof']={'kind':'chain','summary':'Use the statement, then its proof.'}
        target=copy.deepcopy(step['targets'][0])
        target.update(lines=[1,1], sha256=hashlib.sha256(b'theorem sample : True := by\n').hexdigest())
        step['targets'].insert(0,target)
        self.assertEqual([t['lines'] for t,_ in self.check()['1.1-test']], [[1,1],[2,2]])
        step['targets'].append(copy.deepcopy(target))
        with self.assertRaisesRegex(ValueError,'duplicate Lean range'):
            self.check()

    def test_enclosing_declaration_must_be_named_pinned_and_contain_the_excerpt(self):
        target=self.config['steps'][0]['targets'][0]
        target['context']={'declaration':'sample','lines':[1,2],
            'sha256':hashlib.sha256(self.source.read_bytes()).hexdigest(),
            'conclusion':'Truth holds.','explanation':'The constructor proves it.'}
        self.check()
        target['context']['declaration']='unrelated'
        with self.assertRaisesRegex(ValueError,'wrong enclosing declaration'):
            self.check()
        target['context']['declaration']='sample'
        target['context']['lines']=[1,1]
        with self.assertRaisesRegex(ValueError,'does not enclose'):
            self.check()
        target['context']['lines']=[1,2]
        self.source.write_text('theorem sample : False := by\n  trivial\n')
        with self.assertRaisesRegex(ValueError,'enclosing declaration changed'):
            self.check()

    def test_qualified_names_match_the_name_in_the_source(self):
        named = proof_steps.names_declaration
        self.assertTrue(named('Example.sample', 'sample'))
        self.assertTrue(named('Example.sample', '_root_.Example.sample'))
        self.assertTrue(named('Example.instSample', None))
        self.assertFalse(named('Example.resample', 'sample'))
        self.assertFalse(named('Example.sample', None))
        self.assertFalse(named('', None))

    def test_anonymous_and_prioritized_instances(self):
        for line, name in [('instance {n : Nat} : True := by\n', 'Example.instTrue'),
                           ('instance (priority := low) sample : True := by\n', 'Example.sample'),
                           ('public lemma sample : True := by\n', 'Example.sample')]:
            with self.subTest(line=line):
                self.source.write_text(line + '  trivial\n')
                self.config['steps'][0]['targets'][0]['context'] = {'declaration': name, 'lines': [1,2],
                    'sha256': hashlib.sha256(self.source.read_bytes()).hexdigest(), 'conclusion': 'Truth holds.'}
                self.check()

    def test_concise_context_does_not_require_a_second_explanation(self):
        context = {'declaration':'sample', 'lines':[1,2],
            'sha256':hashlib.sha256(self.source.read_bytes()).hexdigest(),
            'conclusion':'The constructor proves truth.'}
        self.config['steps'][0]['targets'][0]['context'] = context
        self.check()
        context['explanation'] = []
        with self.assertRaisesRegex(ValueError, 'optional explanation must be text'):
            self.check()
        del context['explanation']
        context['conclusion'] = ''
        with self.assertRaisesRegex(ValueError, 'needs a mathematical conclusion'):
            self.check()


class DependencyRangeValidation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.packages = self.root / 'packages'
        self.repo = self.packages / 'mathlib'
        self.source = self.repo / 'Mathlib/Example.lean'
        self.source.parent.mkdir(parents=True)
        self.source.write_text('theorem sample : True := by\n  trivial\n')
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        subprocess.run(['git', '-C', str(self.repo), 'add', 'Mathlib/Example.lean'], check=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.name=Test', '-c',
                        'user.email=test@example.invalid', '-c', 'commit.gpgsign=false',
                        'commit', '-qm', 'fixture'], check=True)
        commit = subprocess.check_output(['git', '-C', str(self.repo), 'rev-parse', 'HEAD'], text=True).strip()
        self.config = {'schema': 'cohen-structure-theorem/proof-steps', 'schema_version': 2,
            'library': {'commit': 'a'*40}, 'dependencies': {'mathlib': {
                'url': 'https://github.com/leanprover-community/mathlib4', 'commit': commit}},
            'steps': [{'id': '1.1-test', 'span': 'inline', 'targets': [{
                'package': 'mathlib', 'module': 'Mathlib.Example', 'lines': [2, 2],
                'sha256': hashlib.sha256(b'  trivial\n').hexdigest(), 'role': 'key'}]}]}

    def check(self):
        return proof_steps.read_targets(self.config, self.root, self.packages)

    def test_exact_dependency_range(self):
        self.assertEqual(self.check()['1.1-test'][0][1], '  trivial')

    def test_wrong_dependency_revision(self):
        self.config['dependencies']['mathlib']['commit'] = 'b'*40
        with self.assertRaisesRegex(ValueError, 'pinned revision'):
            self.check()

    def test_edited_dependency_even_outside_snippet(self):
        self.source.write_text('theorem another : True := by\n  trivial\n')
        with self.assertRaisesRegex(ValueError, 'differs from its pinned revision'):
            self.check()

    def test_missing_packages_directory(self):
        with self.assertRaisesRegex(ValueError, 'packages-src'):
            proof_steps.read_targets(self.config, self.root)

    def test_unknown_package_and_wrong_module(self):
        target = self.config['steps'][0]['targets'][0]
        target['package'] = '../escape'
        with self.assertRaisesRegex(ValueError, 'unsupported proof-step package'):
            self.check()
        target['package'] = 'mathlib'
        target['module'] = 'TauCeti.Example'
        with self.assertRaisesRegex(ValueError, 'invalid module'):
            self.check()

    def test_each_package_has_its_own_repository_and_module_roots(self):
        target = self.config['steps'][0]['targets'][0]
        target['package'] = 'stacks'
        with self.assertRaisesRegex(ValueError, 'pinned repository and commit'):
            self.check()
        self.config['dependencies']['stacks'] = dict(self.config['dependencies']['mathlib'])
        with self.assertRaisesRegex(ValueError, 'pinned repository and commit'):
            self.check()
        self.config['dependencies']['stacks']['url'] = 'https://github.com/AxiomMath/Stacks'
        with self.assertRaisesRegex(ValueError, 'invalid module'):
            self.check()

    def test_second_package_is_read_from_its_own_checkout(self):
        repo = self.packages / 'stacks'
        source = repo / 'StacksFrontier/Example.lean'
        source.parent.mkdir(parents=True)
        source.write_text('public structure Sample : Prop where\n  holds : True\n')
        subprocess.run(['git', 'init', '-q', str(repo)], check=True)
        subprocess.run(['git', '-C', str(repo), 'add', 'StacksFrontier/Example.lean'], check=True)
        subprocess.run(['git', '-C', str(repo), '-c', 'user.name=Test', '-c',
                        'user.email=test@example.invalid', '-c', 'commit.gpgsign=false',
                        'commit', '-qm', 'fixture'], check=True)
        commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
        self.config['dependencies']['stacks'] = {'url': 'https://github.com/AxiomMath/Stacks', 'commit': commit}
        whole = b'public structure Sample : Prop where\n  holds : True\n'
        self.config['steps'][0]['targets'][0] = {
            'package': 'stacks', 'module': 'StacksFrontier.Example', 'lines': [1, 2],
            'sha256': hashlib.sha256(whole).hexdigest(), 'role': 'key',
            'context': {'declaration': 'Sample', 'lines': [1, 2], 'sha256': hashlib.sha256(whole).hexdigest(),
                        'conclusion': 'A structure may be the enclosing declaration.'}}
        self.assertEqual(self.check()['1.1-test'][0][1], whole.decode().rstrip('\n'))
        source.write_text('public structure Other : Prop where\n  holds : True\n')
        with self.assertRaisesRegex(ValueError, 'differs from its pinned revision'):
            self.check()


class MathlibResults(unittest.TestCase):
    def setUp(self):
        self.config = {'results': [{'id': '5.1', 'kind': 'lemma', 'title': 'Example', 'links': 'mathlib'},
                                   {'id': '5.2', 'kind': 'example', 'title': 'Example', 'links': 'none'}],
                       'steps': [
            {'id': '1.1-own', 'item': '1.1', 'targets': [{}]},
            {'id': '5.1-dependency', 'item': '5.1', 'targets': [{'package': 'mathlib'}]}]}

    def check(self):
        return proof_steps.mathlib_results(self.config, {'1.1'})

    def test_results_stand_beside_items(self):
        self.assertEqual(self.check(), {'5.1': 'lemma', '5.2': 'example'})

    def test_result_cannot_link_to_tauceti(self):
        self.config['steps'][1]['targets'].append({})
        with self.assertRaisesRegex(ValueError, 'must link to Mathlib'):
            self.check()

    def test_unknown_item_is_rejected(self):
        self.config['steps'][0].update(id='1.2-own', item='1.2')
        with self.assertRaisesRegex(ValueError, 'unknown item'):
            self.check()

    def test_step_under_another_item_is_rejected(self):
        self.config['steps'][0]['item'] = '5.1'
        with self.assertRaisesRegex(ValueError, 'belongs to another item'):
            self.check()

    def test_result_without_a_step_is_rejected(self):
        self.config['steps'].pop()
        with self.assertRaisesRegex(ValueError, 'no linked step'):
            self.check()

    def test_unlinked_result_cannot_own_a_step(self):
        self.config['steps'].append({'id': '5.2-own', 'item': '5.2', 'targets': [{'package': 'mathlib'}]})
        with self.assertRaisesRegex(ValueError, 'cannot own a step'):
            self.check()

    def test_result_must_say_what_it_links_to(self):
        del self.config['results'][0]['links']
        with self.assertRaisesRegex(ValueError, 'links to mathlib, to stacks, to examples, to library'):
            self.check()

    def test_stacks_result_links_to_the_stacks_formalization(self):
        self.config['results'].append({'id': '6.1', 'kind': 'theorem', 'title': 'Example', 'links': 'stacks'})
        self.config['steps'].append({'id': '6.1-statement', 'item': '6.1', 'targets': [{'package': 'stacks'}]})
        self.assertEqual(self.check()['6.1'], 'theorem')
        self.config['steps'][-1]['targets'] = [{'package': 'mathlib'}]
        with self.assertRaisesRegex(ValueError, 'links to the Stacks formalization or to the library'):
            self.check()
        self.config['steps'].pop()
        with self.assertRaisesRegex(ValueError, 'no linked step'):
            self.check()

    def test_stacks_result_may_have_a_step_that_the_library_proves(self):
        self.config['results'].append({'id': '6.1', 'kind': 'theorem', 'title': 'Example', 'links': 'stacks'})
        self.config['steps'].append({'id': '6.1-field', 'item': '6.1', 'targets': [{}]})
        with self.assertRaisesRegex(ValueError, 'needs a step in the Stacks formalization'):
            self.check()
        self.config['steps'].append({'id': '6.1-ring', 'item': '6.1', 'targets': [{'package': 'stacks'}]})
        self.assertEqual(self.check()['6.1'], 'theorem')
        self.config['steps'][-1]['targets'].append({})
        with self.assertRaisesRegex(ValueError, 'links to the Stacks formalization or to the library'):
            self.check()

    def test_example_links_to_the_examples_repository(self):
        self.config['results'].append({'id': '2.4', 'kind': 'example', 'title': 'Example', 'links': 'examples'})
        self.config['steps'].append({'id': '2.4-unit', 'item': '2.4', 'targets': [{'package': 'examples'}]})
        self.assertEqual(self.check()['2.4'], 'example')
        self.config['steps'][-1]['targets'] = [{'package': 'stacks'}]
        with self.assertRaisesRegex(ValueError, 'links to the examples repository, to Mathlib or to the library'):
            self.check()
        self.config['steps'][-1]['targets'] = [{'package': 'examples'}, {'package': 'mathlib'}]
        with self.assertRaisesRegex(ValueError, 'links to the examples repository, to Mathlib or to the library'):
            self.check()

    def test_example_may_have_a_step_that_a_library_states(self):
        self.config['results'].append({'id': '1.2', 'kind': 'example', 'title': 'Example', 'links': 'examples'})
        self.config['steps'].append({'id': '1.2-statement', 'item': '1.2', 'targets': [{'package': 'mathlib'}]})
        with self.assertRaisesRegex(ValueError, 'needs a step in the examples repository'):
            self.check()
        self.config['steps'].append({'id': '1.2-lift', 'item': '1.2', 'targets': [{'package': 'examples'}]})
        self.assertEqual(self.check()['1.2'], 'example')
        self.config['steps'].append({'id': '1.2-section', 'item': '1.2', 'targets': [{}]})
        self.assertEqual(self.check()['1.2'], 'example')

    def library_lemma(self):
        self.config['results'].append({'id': '5.3', 'kind': 'lemma', 'title': 'Example', 'links': 'library'})
        self.config['steps'] += [{'id': '5.3-statement', 'item': '5.3', 'targets': [{}]},
                                 {'id': '5.3-proof', 'item': '5.3', 'targets': [{'package': 'mathlib'}]}]

    def test_library_result_states_a_private_lemma(self):
        self.library_lemma()
        self.assertEqual(self.check(), {'5.1': 'lemma', '5.2': 'example', '5.3': 'lemma'})

    def test_library_result_must_state_a_lemma_of_the_library(self):
        self.library_lemma()
        self.config['steps'][2]['targets'] = [{'package': 'mathlib'}]
        with self.assertRaisesRegex(ValueError, 'statement of a library result'):
            self.check()

    def test_library_result_without_a_step_is_rejected(self):
        self.library_lemma()
        del self.config['steps'][2:]
        with self.assertRaisesRegex(ValueError, 'no linked step'):
            self.check()

    def test_definition_is_a_result_kind(self):
        self.config['results'][1]['kind'] = 'definition'
        self.assertEqual(self.check(), {'5.1': 'lemma', '5.2': 'definition'})

    def test_unknown_kind_is_rejected(self):
        self.config['results'][1]['kind'] = 'remark'
        with self.assertRaisesRegex(ValueError, 'needs a kind and a title'):
            self.check()

    def test_item_listed_twice_is_rejected(self):
        self.config['results'].append({'id': '1.1', 'kind': 'lemma', 'title': 'Example', 'links': 'none'})
        with self.assertRaisesRegex(ValueError, 'also be an item'):
            self.check()


class EquationGeometry(unittest.TestCase):
    class Page:
        def from_top(self, pos):
            return 800-pos['posy']/100

    def test_equation_uses_its_width_and_full_height(self):
        start={'abspage':2, 'posx':20000, 'posy':50000}
        end={'abspage':2, 'posx':38000, 'posy':50000}
        self.assertEqual(proof_steps.equation_box(self.Page(),start,end,[18000,2000,1500],2,100),
                         [2,198,278,184,39])

    def test_misaligned_equation_markers_are_rejected(self):
        start={'abspage':2, 'posx':20000, 'posy':50000}
        end={'abspage':3, 'posx':38000, 'posy':50000}
        with self.assertRaisesRegex(ValueError, 'baseline and page'):
            proof_steps.equation_box(self.Page(),start,end,[18000,2000,1500],2,100)


class SentenceGeometry(unittest.TestCase):
    def test_all_lines_stay_together_in_one_region(self):
        rows=proof_steps.pdf_subjects({'id':'5.1-example','title':'Example'},
            [[6,.3,.4,.5,.02],[6,.1,.42,.4,.02]])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['location'],{'page':6,'rect':[.1,.4,.7,.04]})
        self.assertEqual(rows[0]['extensions'][proof_steps.NS]['quads'],
            [[.3,.4,.8,.4,.8,.42,.3,.42],[.1,.42,.5,.42,.5,.44,.1,.44]])

    def test_page_break_keeps_both_regions(self):
        rows=proof_steps.pdf_subjects({'id':'5.1-example','title':'Example'},
            [[6,.3,.8,.5,.02],[7,.1,.1,.4,.02]])
        self.assertEqual([r['location']['page'] for r in rows],[6,7])
        self.assertNotEqual(*[r['extensions'][proof_steps.NS]['region'] for r in rows])


class AccentRows(unittest.TestCase):
    class Page:
        sy = 1.5

        def __init__(self, picture):
            self.rows = [(3, 9, 7) if c == '#' else None for c in picture]
            self.h = len(self.rows)

        def picture(self):
            return ''.join('.' if row is None else '#' for row in self.rows)

    def joined(self, picture):
        page = self.Page(picture)
        proof_steps.join_accents(page)
        return page.picture()

    def test_accent_joins_the_line_below(self):
        self.assertEqual(self.joined('..##########.....##..##########..'),
                         '..##########.....##############..')

    def test_foot_of_the_line_above_is_left_alone(self):
        self.assertEqual(self.joined('..##########.##...##########..'),
                         '..##########.##...##########..')

    def test_distant_and_thick_runs_are_left_alone(self):
        for picture in ['..##....##########..', '..######..##########..', '..##..']:
            self.assertEqual(self.joined(picture), picture)

    def test_accent_on_the_first_line_of_a_page(self):
        self.assertEqual(self.joined('#.##########'), '############')


class ExportIntegrity(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'informal').mkdir()
        (self.root/'pdf-overlay').mkdir()
        for rel in ['informal/proofsteps.json', 'informal/items.json', 'pdf-overlay/annotations.bundle.json']:
            (self.root/rel).write_bytes((proof_steps.ROOT/rel).read_bytes())

    def test_exported_ranges_match_the_curation(self):
        proof_steps.check_export(self.root)

    def alter(self, what):
        p=self.root/'pdf-overlay/annotations.bundle.json'
        v=json.loads(p.read_text())
        row=next(r['annotation'] for r in v['annotations'] if r['annotation'].get('kind')=='proof_step')
        ext=row['object'][0]['extensions'][proof_steps.NS]
        what(ext)
        p.write_text(json.dumps(v))

    def test_edited_snippet_is_rejected(self):
        self.alter(lambda ext: ext['snippet'].update(text='  sorry'))
        with self.assertRaisesRegex(ValueError, 'snippet differs'):
            proof_steps.check_export(self.root)

    def test_wrong_destination_is_rejected(self):
        self.alter(lambda ext: ext['destination'].update(href='https://example.org/wrong'))
        with self.assertRaisesRegex(ValueError, 'destination'):
            proof_steps.check_export(self.root)

    def test_edited_mathematical_context_is_rejected(self):
        self.alter(lambda ext: ext['proof_context'].update(conclusion='An unsupported claim.'))
        with self.assertRaisesRegex(ValueError, 'proof context differs'):
            proof_steps.check_export(self.root)

    def test_repeated_region_that_discards_a_line_is_rejected(self):
        p=self.root/'pdf-overlay/annotations.bundle.json'
        v=json.loads(p.read_text())
        row=next(r['annotation'] for r in v['annotations'] if r['annotation'].get('kind')=='proof_step')
        row['subject'].append(copy.deepcopy(row['subject'][0]))
        p.write_text(json.dumps(v))
        with self.assertRaisesRegex(ValueError,'repeated region'):
            proof_steps.check_export(self.root)

    def test_missing_sentence_quads_are_rejected(self):
        p=self.root/'pdf-overlay/annotations.bundle.json'
        v=json.loads(p.read_text())
        row=next(r['annotation'] for r in v['annotations'] if r['annotation'].get('kind')=='proof_step')
        row['subject'][0]['extensions'][proof_steps.NS].pop('quads',None)
        p.write_text(json.dumps(v))
        with self.assertRaisesRegex(ValueError,'sentence quadrilaterals'):
            proof_steps.check_export(self.root)

    def test_notion_without_its_lean_is_rejected(self):
        p=self.root/'pdf-overlay/annotations.bundle.json'
        v=json.loads(p.read_text())
        row=next(r['annotation'] for r in v['annotations'] if r['annotation']['id'].startswith('notion:'))
        row['object'][0]['extensions'][proof_steps.NS].pop('snippet')
        p.write_text(json.dumps(v))
        with self.assertRaisesRegex(ValueError,'no Lean excerpt'):
            proof_steps.check_export(self.root)


if __name__ == '__main__':
    unittest.main()
